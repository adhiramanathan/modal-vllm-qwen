import os
import modal

MODEL_NAME = os.environ.get("MODEL_NAME", "Qwen/Qwen2.5-Coder-32B-Instruct")

app = modal.App("llm-eval-cache-weights")

volume = modal.Volume.from_name("model-weights", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("huggingface_hub[hf_transfer]", "hf_transfer")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1"})
)


@app.function(
    image=image,
    volumes={"/model-weights": volume},
    timeout=7200,
)
def download_model(model_name: str = MODEL_NAME):
    from huggingface_hub import snapshot_download

    dest = f"/model-weights/{model_name}"
    print(f"Downloading {model_name} → {dest}")
    snapshot_download(
        repo_id=model_name,
        local_dir=dest,
        token=os.environ.get("HF_TOKEN"),
    )
    volume.commit()
    print("Done.")


@app.local_entrypoint()
def main():
    download_model.remote(MODEL_NAME)
