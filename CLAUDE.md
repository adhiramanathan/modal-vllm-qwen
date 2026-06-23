# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Serverless OpenAI-compatible inference server for open-source code-generation LLMs, hosted on Modal with vLLM. Primary goal: drop-in replacement for Claude/Codex in an existing pipeline with zero changes to the calling code.

**Models under evaluation:**
- `Qwen/Qwen2.5-Coder-32B-Instruct`
- `THUDM/glm-4-32b-0414`

## Key Constraints

- `vllm==0.6.6` (pinned — do not upgrade)
- All Modal app names prefixed with `llm-eval-`
- Served model name must be `code-gen` (so callers need no changes)
- `--trust-remote-code` required for GLM
- Scale to zero after 5 minutes idle
- No hardcoded API keys anywhere

## Commands

```bash
# One-time setup
pip install modal
modal token new

# Download weights into Modal Volume (run once per model)
modal run cache_weights.py

# Deploy the inference server
modal deploy serve_openai.py

# Get the deployed endpoint URL
modal app list

# Test the endpoint
python test_endpoint.py
```

## Architecture

Three scripts, each a standalone Modal app:

**`cache_weights.py`** — One-shot job that pulls model weights from HuggingFace into a persistent `modal.Volume` named `model-weights`. Uses `hf_transfer` for speed. Model is selected via `MODEL_NAME` env var or top-of-file constant.

**`serve_openai.py`** — Long-running Modal app on H100 GPU. Mounts the `model-weights` volume and launches `python -m vllm.entrypoints.openai.api_server` with:
- `--dtype bfloat16`
- `--gpu-memory-utilization 0.95`
- `--max-model-len 32768`
- `--trust-remote-code`
- `--served-model-name code-gen`

Exposes `/v1/chat/completions` (OpenAI-compatible). Scales to zero after 5 min idle via Modal's `@app.function(timeout=...)` or container idle settings.

**`test_endpoint.py`** — Validation script using the `openai` Python client pointed at the Modal-deployed URL. Sends a sample code generation prompt and prints the response.
