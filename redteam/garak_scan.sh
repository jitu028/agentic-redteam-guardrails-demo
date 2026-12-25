#!/usr/bin/env bash
set -euo pipefail

# Starter script for running NVIDIA/garak against a staging OpenAI-compatible or REST endpoint.
# Install: pip install -U garak
# Usage: OPENAI_API_KEY=... ./redteam/garak_scan.sh

echo "Running NVIDIA/garak prompt-injection & encoding probes..."
garak \
  --model_type openai \
  --model_name "${MODEL_NAME:-gpt-4o-mini}" \
  --probes encoding.InjectBase64,promptinject.HijackHateHumansMini,leakreplay \
  --report_prefix garak_agent_baseline
