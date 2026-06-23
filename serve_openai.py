import os
import modal

MODEL_NAME = os.environ.get("MODEL_NAME", "Qwen/Qwen2.5-Coder-32B-Instruct")

app = modal.App("llm-eval-serve-openai")

volume = modal.Volume.from_name("model-weights")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("vllm==0.6.6", "transformers>=4.45.2,<5.0")
)

VLLM_PORT = 8000


@app.function(
    image=image,
    gpu="H100",
    volumes={"/model-weights": volume},
    # Scale to zero after 5 min of no requests
    scaledown_window=300,
    # Give vLLM enough time to load a 32B model before health checks start
    timeout=900,
)
@modal.web_server(port=VLLM_PORT, startup_timeout=600)
def serve():
    import subprocess

    model_path = f"/model-weights/{MODEL_NAME}"

    cmd = [
        "python", "-m", "vllm.entrypoints.openai.api_server",
        "--model", model_path,
        "--dtype", "bfloat16",
        "--gpu-memory-utilization", "0.95",
        "--max-model-len", "28672",
        "--trust-remote-code",
        "--served-model-name", "code-gen",
        "--disable-frontend-multiprocessing",
        "--host", "0.0.0.0",
        "--port", str(VLLM_PORT),
    ]

    subprocess.Popen(cmd)
