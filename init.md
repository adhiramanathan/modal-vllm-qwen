
**Set up a Modal + vLLM serverless inference server for open-source LLM code generation.**

Context:
- We're evaluating open-source LLMs (Qwen2.5-Coder-32B-Instruct and THUDM/glm-4-32b-0414) as drop-in replacements for Claude/Codex in a code generation pipeline.
- The server should expose an OpenAI-compatible `/v1/chat/completions` endpoint so we can swap it in with zero changes to the calling code.
- Scale: dev/eval only — scale-to-zero is fine, cold starts are acceptable.

Tasks:
1. Install and authenticate the Modal CLI (`pip install modal && modal token new`).
2. Create `cache_weights.py` — a Modal script that downloads the model weights from HuggingFace into a persistent Modal Volume named `model-weights`. Support both Qwen and GLM via a `MODEL_NAME` env var or top-of-file constant. Use `hf_transfer` for fast downloads.
3. Create `serve_openai.py` — a Modal app that launches vLLM's built-in OpenAI API server (`python -m vllm.entrypoints.openai.api_server`) on H100, reading weights from the volume. Key flags: `--dtype bfloat16`, `--gpu-memory-utilization 0.95`, `--max-model-len 32768`, `--trust-remote-code` (required for GLM), `--served-model-name code-gen`. Scale to zero after 5 min idle.
4. Create a `test_endpoint.py` that calls the deployed endpoint using the `openai` Python client and sends a sample code generation prompt, printing the response.
5. Add a `README.md` with the exact commands to run each step in order.

Use `vllm==0.6.6` pinned. All Modal app names should be prefixed with `llm-eval-`. Do not hardcode any API keys.
