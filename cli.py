import argparse
import os
import sys

from openai import OpenAI


def main():
    parser = argparse.ArgumentParser(description="Query the vLLM code-gen endpoint")
    parser.add_argument("prompt", nargs="?", help="Prompt text (positional)")
    parser.add_argument("--prompt", dest="prompt_flag", help="Prompt text (flag form)")
    parser.add_argument("--output", "-o", help="Also write the response to this file")
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--model", default="code-gen")
    args = parser.parse_args()

    prompt = args.prompt or args.prompt_flag
    if not prompt and not sys.stdin.isatty():
        prompt = sys.stdin.read().strip()
    if not prompt:
        parser.error("Provide a prompt as a positional arg, via --prompt, or via stdin")

    url = os.environ.get("MODAL_ENDPOINT_URL")
    if not url:
        sys.exit("Set MODAL_ENDPOINT_URL to the deployed Modal app URL")

    client = OpenAI(
        base_url=f"{url.rstrip('/')}/v1",
        api_key=os.environ.get("VLLM_API_KEY", "unused"),
    )

    chunks = []
    stream = client.chat.completions.create(
        model=args.model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=args.max_tokens,
        stream=True,
    )
    for chunk in stream:
        text = chunk.choices[0].delta.content or ""
        print(text, end="", flush=True)
        chunks.append(text)
    print()

    if args.output:
        with open(args.output, "w") as f:
            f.write("".join(chunks))
        print(f"\nSaved to {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
