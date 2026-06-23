"""
Usage:
    MODAL_ENDPOINT_URL=https://your-app-url.modal.run python test_endpoint.py
"""
import os
import sys
from openai import OpenAI

url = os.environ.get("MODAL_ENDPOINT_URL")
if not url:
    sys.exit("Set MODAL_ENDPOINT_URL to the deployed Modal app URL (modal app list)")

api_key = os.environ.get("VLLM_API_KEY", "unused")

client = OpenAI(
    base_url=f"{url.rstrip('/')}/v1",
    api_key=api_key,
)

prompt = (
    "Write a Python function that calculates the nth Fibonacci number "
    "using dynamic programming. Include type hints and a brief docstring."
)

print(f"Sending prompt to {url}\n")
response = client.chat.completions.create(
    model="code-gen",
    messages=[{"role": "user", "content": prompt}],
    max_tokens=512,
    temperature=0.2,
)

print(response.choices[0].message.content)
