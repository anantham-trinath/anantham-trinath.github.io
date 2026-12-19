"""
chat_cli.py — talk to the tiny GPT in your terminal, with streaming output.

Run:   python chat_cli.py
       python chat_cli.py --temperature 0 --max-tokens 30
Type a prompt and press Enter. Type "quit" to exit.
"""
import argparse
import sys
import time

from tiny_runtime import TinyModel


def main():
    parser = argparse.ArgumentParser(description="Chat with the tiny GPT")
    parser.add_argument("--temperature", type=float, default=0.8, help="0 = always pick the top token")
    parser.add_argument("--top-k", type=int, default=5, help="only sample from the k best tokens")
    parser.add_argument("--max-tokens", type=int, default=40, help="stop after this many tokens")
    parser.add_argument("--delay", type=float, default=0.03, help="seconds between characters")
    args = parser.parse_args()

    tiny = TinyModel()
    print(f"tiny GPT loaded · temperature={args.temperature} top_k={args.top_k} max_tokens={args.max_tokens}")
    print('try: "the capital of india is"   (type "quit" to exit)\n')

    while True:
        try:
            prompt = input("you> ").strip().lower()
        except EOFError:
            break
        if prompt in ("quit", "exit"):
            break
        if not prompt:
            continue
        unknown = tiny.unknown_chars(prompt)
        if unknown:
            print(f"gpt> sorry, I never saw these characters in training: {' '.join(unknown)}\n")
            continue

        print(f"gpt> {prompt}", end="", flush=True)
        for ch in tiny.stream(prompt, args.max_tokens, args.temperature, args.top_k):
            print(ch, end="", flush=True)  # stream: show each token as soon as it is ready
            time.sleep(args.delay)
        print("\n")


if __name__ == "__main__":
    sys.exit(main())
