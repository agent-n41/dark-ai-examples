"""Score a local JSON file with four exact comparisons per product brief."""
import json
from pathlib import Path
import sys


def load(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not all(
        isinstance(row, dict) and isinstance(row.get("id"), str) for row in rows
    ):
        raise ValueError("Provide a JSON array with a string id on each row.")
    result = {row["id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("Each id must appear exactly once.")
    return result


def score(path):
    expected = load(Path(__file__).with_name("expected.json"))
    actual = load(path)
    if actual.keys() != expected.keys():
        raise ValueError("Use exactly the three brief ids a, b and c.")
    total = correct = 0
    for label, reference in expected.items():
        mismatches = []
        for field in ("sku", "image_count", "aspect_ratio", "copy_space"):
            total += 1
            value = actual[label].get(field)
            target = reference[field]
            if type(value) is type(target) and value == target:
                correct += 1
            else:
                mismatches.append(field)
        print(label, ", ".join(mismatches) if mismatches else "OK")
    print(f"{correct}/{total} exact fields")
    return int(correct != total)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 score.py results.json")
    try:
        sys.exit(score(sys.argv[1]))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
