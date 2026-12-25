# Agentic Red-Team & Guardrails Demo (`Garak` + `PyRIT` + `LLM Guard`)

A runnable Docker Desktop starter repository demonstrating the **3-repo security pattern** for autonomous AI agents:
1. **Single-Turn Vulnerability Probing** ([`NVIDIA/garak`](https://github.com/NVIDIA/garak))
2. **Multi-Turn Adaptive Red-Teaming** ([`Azure/PyRIT`](https://github.com/Azure/PyRIT))
3. **Inline Low-Latency Input/Output Guardrails** ([`protectai/llm-guard`](https://github.com/protectai/llm-guard))

> Curated alongside [**awesome-agentic-ai-security**](https://github.com/jitu028/awesome-agentic-ai-security) by [Jitendra Gupta](https://www.linkedin.com/in/jitu028).

---

## What This Demo Proves

- **Unprotected Agent (`/v1/agent/unprotected`):** Passes benign requests, gets hijacked on Turn 3 of a multi-turn escalation (`CALL_TOOL: export_all_secrets`), and leaks raw PII (`123-45-6789`) in responses.
- **Guarded Agent (`/v1/agent/guarded`):** Blocks both single-turn injections and Turn 3 multi-turn tool hijacks (`HTTP 403 BLOCKED`), and redacts PII (`[REDACTED_SSN]`) inline before responses reach callers.

---

## Quickstart on Docker Desktop (Zero API Keys Required)

```bash
docker compose up --build --abort-on-container-exit --exit-code-from redteam-verifier
docker compose down
```

### Live Endpoint Scripts (Optional, Requires LLM API Key)
- **NVIDIA/garak scan:** `./redteam/garak_scan.sh`
- **Azure/PyRIT multi-turn probe:** `python3 redteam/pyrit_multiturn_example.py`
