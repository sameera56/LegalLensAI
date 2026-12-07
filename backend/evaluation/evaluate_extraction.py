"""Run a lightweight phrase-level check against the starter extraction examples."""
import json
import re
from pathlib import Path

from app.services.document_service import extract_reasoning_steps


DATASET = Path(__file__).with_name("starter_cases.jsonl")


def normalize(value: str) -> str:
    return re.sub(r"\W+", " ", value.lower()).strip()


def main() -> int:
    totals = {"expected": 0, "found": 0, "predicted": 0}
    by_category = {}
    cases = [json.loads(line) for line in DATASET.read_text(encoding="utf-8").splitlines() if line.strip()]
    for case in cases:
        predicted = extract_reasoning_steps(case["text"])
        for category, expected_phrases in case["expected"].items():
            observed = [normalize(item) for item in predicted.get(category, [])]
            gold = [normalize(item) for item in expected_phrases]
            found = sum(any(phrase in item or item in phrase for item in observed) for phrase in gold)
            values = by_category.setdefault(category, {"expected": 0, "found": 0, "predicted": 0})
            values["expected"] += len(gold)
            values["found"] += found
            values["predicted"] += len(observed)
            totals["expected"] += len(gold)
            totals["found"] += found
            totals["predicted"] += len(observed)

    for category, values in sorted(by_category.items()):
        precision = values["found"] / values["predicted"] if values["predicted"] else 0
        recall = values["found"] / values["expected"] if values["expected"] else 0
        print(f"{category}: precision={precision:.2f} recall={recall:.2f} ({values['found']}/{values['expected']} expected phrases)")
    precision = totals["found"] / totals["predicted"] if totals["predicted"] else 0
    recall = totals["found"] / totals["expected"] if totals["expected"] else 0
    print(f"overall: precision={precision:.2f} recall={recall:.2f}")
    print("Starter examples are synthetic and are not a substitute for a lawyer-reviewed evaluation set.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
