r"""Run the evaluation test set against the agent and print a quality score.

Usage:
    .\.venv\Scripts\python -m evals.run_evals                      # engineered prompt
    .\.venv\Scripts\python -m evals.run_evals --variant v1_naive   # naive "before"

For each case, the agent answers the customer message (with no prior history),
and we check whether the reply contains the expected concepts. Prints a per-case
result and an overall pass rate you can quote in your pitch.

Run it once per prompt variant to produce the before/after table in
PROMPT_ENGINEERING.md.
"""

import argparse

from evals.testset import CASES
from src.agent import reply
from src.prompts import DEFAULT_VARIANT, VARIANTS


def check(answer: str, expect: list[list[str]]) -> tuple[bool, list[str]]:
    """Return (passed, missing) — passed if every expect-group has a match."""
    low = answer.lower()
    missing = []
    for group in expect:
        if not any(variant.lower() in low for variant in group):
            missing.append(" / ".join(group))
    return (len(missing) == 0, missing)


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the agent against the eval set.")
    parser.add_argument(
        "--variant",
        choices=list(VARIANTS),
        default=DEFAULT_VARIANT,
        help="Prompt variant to evaluate (default: %(default)s).",
    )
    args = parser.parse_args()

    passed = 0
    print(f"\n=== MechanicGPT Evals — prompt variant: {args.variant} ===\n")
    for case in CASES:
        try:
            answer = reply([], case["message"], variant=args.variant)
        except Exception as e:
            print(f"[ERROR] {case['id']}: {e}")
            continue

        ok, missing = check(answer, case["expect"])
        passed += ok
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {case['id']}")
        if not ok:
            print(f"        missing: {missing}")
            print(f"        reply  : {answer[:160]}...")

    total = len(CASES)
    rate = passed / total * 100 if total else 0
    print(f"\nScore ({args.variant}): {passed}/{total} passed  ({rate:.0f}%)\n")


if __name__ == "__main__":
    main()
