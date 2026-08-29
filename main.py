"""CLI entry point.

Usage:
    python main.py "What caused the 2008 financial crisis?"
"""
import sys
import json

from config import validate_settings
from graph import run_pipeline


def main():
    problems = validate_settings()
    for p in problems:
        print(f"[config warning] {p}", file=sys.stderr)

    if len(sys.argv) < 2:
        print('Usage: python main.py "<your query>"', file=sys.stderr)
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    print(f"Running pipeline for: {query}\n")

    result = run_pipeline(query)

    print(result.get("final_output", "(no output produced)"))

    if result.get("errors"):
        print("\n--- Warnings/errors during run ---", file=sys.stderr)
        for e in result["errors"]:
            print(f"- {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
