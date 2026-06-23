# Modal vLLM Inference Server

Serverless OpenAI-compatible inference for `Qwen2.5-Coder-32B-Instruct` and `THUDM/glm-4-32b-0414`, running on H100 via Modal + vLLM. Exposes `/v1/chat/completions` so it drops in as a replacement for any OpenAI-compatible client.

## Setup

```bash
pip install modal openai
modal token new
```

If the model you want requires a HuggingFace token, create a Modal secret named `huggingface-secret` with an `HF_TOKEN` key:

```bash
modal secret create huggingface-secret HF_TOKEN=hf_...
```

## Steps

### 1. Download model weights

```bash
# Default: Qwen2.5-Coder-32B-Instruct
modal run cache_weights.py

# Switch to GLM
MODEL_NAME=THUDM/glm-4-32b-0414 modal run cache_weights.py
```

This downloads weights into a persistent Modal Volume named `model-weights`. Only needs to run once per model.

### 2. Deploy the inference server

```bash
# Default: Qwen2.5-Coder-32B-Instruct
modal deploy serve_openai.py

# Switch to GLM
MODEL_NAME=THUDM/glm-4-32b-0414 modal deploy serve_openai.py
```

The server scales to zero after 5 minutes of inactivity. Cold starts for a 32B model take ~5–8 minutes.

### 3. Get the endpoint URL

```bash
modal app list
# Look for llm-eval-serve-openai and copy the URL
```

### 4. Test the endpoint

```bash
MODAL_ENDPOINT_URL=https://your-app-url.modal.run python test_endpoint.py
```

## Calling from code

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://your-app-url.modal.run/v1",
    api_key="unused",
)

response = client.chat.completions.create(
    model="code-gen",
    messages=[{"role": "user", "content": "..."}],
)
```

## Switching models

Set `MODEL_NAME` when running either script. The value must match a path already downloaded into the `model-weights` volume:

| Model | `MODEL_NAME` |
|---|---|
| Qwen 2.5 Coder 32B | `Qwen/Qwen2.5-Coder-32B-Instruct` |
| GLM-4 32B | `THUDM/glm-4-32b-0414` |
