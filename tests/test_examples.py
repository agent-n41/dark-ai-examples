"""Run from the repository root with python3 -B -m unittest discover -s tests."""

import csv
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUDGET = ROOT / "skills" / "darkapi-batch-cost"
MODEL = "deepseek/deepseek-v4.1-flash"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-I", str(BUDGET / "scripts" / "estimate.py"), *map(str, args)],
        cwd=ROOT, text=True, capture_output=True, timeout=10,
    )


def batch(*outputs, requests=1_000, inputs=10_000, model=MODEL):
    return run_cli("--model", model, "--requests", requests, "--input", inputs, "--output", *outputs)


class BudgetTests(unittest.TestCase):
    def result(self, command):
        self.assertEqual(command.returncode, 0, command.stderr)
        return json.loads(command.stdout)

    def test_compare_and_reverse(self):
        result = self.result(batch(2000, 5000))
        self.assertEqual(result["rates_as_of_utc"], "2026-12-14")
        self.assertEqual(result["totals_usd"], ["2.16", "3.60"])
        self.assertEqual(result["change_usd"], "1.44")
        self.assertEqual(self.result(batch(5000, 2000))["change_usd"], "-1.44")
        self.assertEqual(Decimal(self.result(batch(2000, 2000))["change_usd"]), 0)

    def test_single_estimate_keeps_subcent_precision(self):
        result = self.result(batch(0, requests=1, inputs=1))
        self.assertEqual(result["totals_usd"], ["0.00000012"])
        self.assertNotIn("change_usd", result)

    def test_exact_limits(self):
        result = self.result(batch(32768, inputs=256000 - 32768, requests=1_000_000_000))
        self.assertEqual(Decimal(result["totals_usd"][0]), Decimal("42516480"))

    def test_invalid_inputs_return_no_estimate(self):
        for name, command in [
            ("unknown ID", batch(1, model="unknown")),
            ("zero requests", batch(1, requests=0)),
            ("too many requests", batch(1, requests=1_000_000_001)),
            ("zero input", batch(1, inputs=0)),
            ("fraction", batch(1, inputs="10.5")),
            ("negative reply", batch(-1)),
            ("scientific notation", batch("1e6")),
            ("nonfinite", batch("NaN")),
            ("huge number", batch("9" * 5000)),
            ("too many replies", batch(1, 2, 3)),
            ("missing reply", batch()),
            ("output limit", batch(1, 32769)),
            ("context limit", batch(2, 1, inputs=255999)),
            ("missing arguments", run_cli()),
            ("mixed modes", run_cli("--list", "--input", "0")),
        ]:
            with self.subTest(case=name):
                self.assertEqual(command.returncode, 2, command.stderr)
                self.assertEqual(command.stdout, "")
                self.assertNotIn("Traceback", command.stderr)

    def test_snapshot_matches_browser_calculator(self):
        page = (ROOT / "batch-cost.html").read_text(encoding="utf-8")
        models = json.JSONDecoder(parse_float=Decimal).raw_decode(page.split("const models=", 1)[1])[0]
        with (BUDGET / "references" / "rates-2026-12-14.csv").open(encoding="utf-8") as data:
            rows = list(csv.DictReader(data))
        self.assertEqual(len(rows), 27)
        table = {row["model"]: row for row in rows}
        self.assertEqual(sorted(table), sorted(model["id"] for model in models))
        self.assertEqual(self.result(run_cli("--list"))["models"], sorted(table))
        for model in models:
            with self.subTest(model=model["id"]):
                row = table[model["id"]]
                self.assertEqual(Decimal(row["input_usd_per_million"]), model["input"])
                self.assertEqual(Decimal(row["output_usd_per_million"]), model["output"])
                self.assertEqual(int(row["context_tokens"]), model["limit"])
                self.assertEqual(int(row["max_output_tokens"]), model["max"])
                result = self.result(batch(2000, 5000, model=model["id"]))
                expected = [10 * model["input"] + n * model["output"] for n in (2, 5)]
                self.assertEqual(list(map(Decimal, result["totals_usd"])), expected)


class ShotListTests(unittest.TestCase):
    def test_portable_sample_matches_public_shots_and_workflow_fields(self):
        sample = ROOT / "skills" / "darkgen-shot-list" / "references" / "darkgen-shot-list.csv"
        self.assertEqual(sample.read_text(encoding="utf-8"), (ROOT / sample.name).read_text(encoding="utf-8"))
        workflow = json.loads((ROOT / "packshot-handoff.n8n.json").read_text(encoding="utf-8"))
        edit = next(node for node in workflow["nodes"] if node["name"] == "Write your brief")
        fields = edit["parameters"]["assignments"]["assignments"]
        with sample.open(encoding="utf-8", newline="") as data:
            rows = list(csv.DictReader(data))
        self.assertEqual(len({row["Shot"] for row in rows}), 6)
        for row in rows:
            self.assertTrue(row["Human check"] and row["Target crop"])
            for field in fields:
                value = row[field["name"]]
                self.assertTrue(value.strip())
                if field["type"] == "number":
                    self.assertTrue(value.isdecimal())
