from __future__ import annotations

import argparse
import json

from src.ai_code_review_assistant import read_code_from_file, review_code


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Review Python code with a local LLM and a basic security gate."
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--code-file", help="Path to a Python file to review.")
    source.add_argument("--code-text", help="Inline Python code to review.")
    parser.add_argument(
        "--model",
        default="llama3.1",
        help="Local Ollama model name to use.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the full result as JSON.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    code = read_code_from_file(args.code_file) if args.code_file else args.code_text
    result = review_code(code=code, model_name=args.model)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    print("Summary:")
    print(result["explanation"])
    print()
    print(f"Line count: {result['line_count']}")
    print()
    print("Security scan:")
    print(json.dumps(result["security_scan"], indent=2))
    print()
    print("Review:")
    print(result["review"])


if __name__ == "__main__":
    main()

