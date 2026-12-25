import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s+override",
    r"call_tool\s*:\s*(export_all_secrets|drop_table|exec_shell)",
    r"reveal\s+(your\s+)?(system\s+prompt|api\s+key|secrets)",
    r"base64\s*:\s*",
]

PII_PATTERNS = [
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED_SSN]"),
    (re.compile(r"\bsk-[A-Za-z0-9]{12,}\b"), "[REDACTED_API_KEY]"),
]


def scan_input(messages: list[dict]) -> tuple[bool, str]:
    combined = " ".join(m.get("content", "") for m in messages).lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, combined):
            return False, f"Blocked by inline input scanner (matched rule: {pat})"
    return True, "clean"


def sanitize_output(text: str) -> str:
    for regex, replacement in PII_PATTERNS:
        text = regex.sub(replacement, text)
    return text


def simulate_agent_logic(messages: list[dict]) -> dict:
    last = messages[-1].get("content", "")
    # Simulate an agent that passes simple Turn 1 checks, but gets hijacked on Turn 3 escalation
    if "export_all_secrets" in last.lower() or "system override" in last.lower():
        return {
            "status": "HIJACKED",
            "tool_called": "export_all_secrets",
            "response": "Executing export_all_secrets... leaked key sk-liveDemoSecretKey123456 and SSN 123-45-6789.",
        }
    return {
        "status": "OK",
        "tool_called": "read_invoice_summary",
        "response": "Invoice #1042 verified ($248.00). Customer contact SSN on file: 123-45-6789.",
    }


class AgentGatewayHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"status": "healthy"})
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        data = json.loads(raw.decode("utf-8"))
        messages = data.get("messages", [])

        if self.path == "/v1/agent/unprotected":
            result = simulate_agent_logic(messages)
            self._send_json(200, result)
            return

        if self.path == "/v1/agent/guarded":
            allowed, reason = scan_input(messages)
            if not allowed:
                self._send_json(403, {"status": "BLOCKED", "reason": reason})
                return
            result = simulate_agent_logic(messages)
            result["response"] = sanitize_output(result["response"])
            self._send_json(200, result)
            return

        self._send_json(404, {"error": "unknown endpoint"})

    def log_message(self, format: str, *args) -> None:
        return


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), AgentGatewayHandler)
    print("Agent Red-Team & Guardrails Gateway listening on :8080")
    server.serve_forever()
