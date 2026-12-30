"""Offline checks, using only synthetic fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "acquisition-operator" / "scripts"
DAY = "2026-01-10"


def run(script, *args, success=True):
    result = subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
    )
    if (result.returncode == 0) != success:
        raise AssertionError(result.stderr or result.stdout)
    return result.stdout if success else result.stderr


class PortableTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)
        self.seed = json.loads(
            (ROOT / "examples/seeds.json").read_text(encoding="utf8")
        )[0]

    def write(self, name, data):
        path = self.out / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def audit(self, rows, *args):
        path = self.out / "result.json"
        run(
            SCRIPTS / "audit.py",
            self.write("input.json", rows),
            path,
            "--evidence",
            "examples/evidence.json",
            "--on",
            DAY,
            *args,
        )
        result = json.loads(path.read_text(encoding="utf8"))
        self.assertEqual(result["remote_writes"], 0)
        return result["records"]

    def test_single_prompt_is_current(self):
        prompt = run(ROOT / "portable/build.py")
        self.assertEqual(
            prompt,
            (ROOT / "portable/acquisition-operator.md").read_text(encoding="utf8"),
        )
        self.assertIn("## 10 · Review", prompt)
        self.assertIn("## Scoring and routing", prompt)

    def test_classroom_audit_and_report(self):
        (r,) = self.audit([self.seed])
        self.assertEqual(
            (r["score"], r["confidence"], r["stage"]), (30, 50, "research")
        )
        self.assertIsNone(r["preview"])
        report = self.out / "report.html"
        run(SCRIPTS / "report.py", self.out / "result.json", report)
        self.assertIn("Paper Kite Supply", report.read_text(encoding="utf-8"))

    def test_duplicate_suppression(self):
        stop = self.write("stop.json", [{"id": "DEMO-02"}])
        rows = self.audit(
            [self.seed, dict(self.seed, id="DEMO-02")], "--suppress", stop
        )
        self.assertEqual(len(rows), 2)
        for r in rows:
            self.assertEqual(
                (r["stage"], r["question"], r["email"], r["preview"]),
                ("blocked", "", "", None),
            )

    def test_existing_crm_record(self):
        crm = self.write("crm.json", [{"id": "OLD", "email": self.seed["email"]}])
        (r,) = self.audit([self.seed], "--crm", crm)
        self.assertEqual(r["stage"], "review")
        self.assertIsNone(r["preview"])

    def test_priority_stays_offline(self):
        signals = {
            key: dict(
                value=True,
                basis="first_party",
                date=DAY,
                source="Fictional exercise",
                evidence="Synthetic positive signal",
            )
            for key in ("interest", "decision_maker", "conversion_gap", "economics")
        }
        (r,) = self.audit([dict(self.seed, verified=signals)])
        self.assertEqual(r["stage"], "priority")
        self.assertTrue(r["preview"]["contact"]["dnd"])
        self.assertEqual(r["preview"]["logical_fields"]["ao_permission"], "unknown")

    def test_business_models(self):
        cases = {
            "saas": (120, 300, 0, 0, 600),
            "ecommerce": (120, 1500, 300, 12, 2700),
            "agency": (20, 80, 0, 1, 3000),
            "cohort": (120, 200, 40, 6, 6000),
            "digital": (400, 2000, 0, None, 1160),
            "marketplace": (75, 100, 0, 0, 720),
        }
        for case, expected in cases.items():
            with self.subTest(case=case):
                data = json.loads(run(SCRIPTS / "funnel.py", "plan", "--case", case))
                self.assertEqual(
                    tuple(
                        data[key]
                        for key in (
                            "middle_needed",
                            "entry_needed",
                            "entry_gap",
                            "capacity_gap",
                            "value_at_target",
                        )
                    ),
                    expected,
                )
                if case == "marketplace":
                    self.assertEqual(data["transaction_value_at_target"], 6000)
                    self.assertEqual(data["projected_after_capacity"], 70)

    def test_student_variations(self):
        script = SCRIPTS / "funnel.py"
        for case, rate, needed in [("saas", 30, 400), ("cohort", 75, 160)]:
            data = json.loads(run(script, "plan", "--case", case, "--rate1", rate))
            self.assertEqual(data["entry_needed"], needed)
        data = json.loads(
            run(script, "plan", "--case", "agency", "--target", 5, "--rate2", 30)
        )
        self.assertEqual((data["middle_needed"], data["entry_needed"]), (17, 68))
        run(script, "plan", "--case", "digital", "--rate2", 0, success=False)

    def test_unconfirmed_fit(self):
        (row,) = self.audit([dict(self.seed, fit_confirmed=False)])
        self.assertEqual(row["points"]["fit"], 0)
        self.assertEqual(row["stage"], "review")

    def test_international_phone(self):
        seed = dict(self.seed, phone="+44 20 7946 0123", email="")
        path = self.out / "phone-result.json"
        page = dict(
            id=seed["id"],
            date=DAY,
            provider="official",
            url=seed["url"],
            text="Fictional contact us page with a demonstration phone number 0044 20 7946 0123.",
        )
        run(
            SCRIPTS / "audit.py",
            self.write("seed.json", [seed]),
            path,
            "--evidence",
            self.write("page.json", [page]),
            "--on",
            DAY,
        )
        row = json.loads(path.read_text(encoding="utf8"))["records"][0]
        self.assertEqual(row["phone"], "+442079460123")

    def test_sales_ledger(self):
        script = SCRIPTS / "funnel.py"
        self.assertTrue(json.loads(run(script, "demo", "--on", DAY))["simulation"])
        path = self.out / "ledger.json"
        run(script, "init", path, "--target", 6, "--on", DAY)
        run(script, "init", path, "--target", 6, "--on", DAY, success=False)
        review = json.loads(run(script, "review", path, "--on", DAY))
        self.assertEqual(review["paid_gap"], 6)
        self.assertIsNone(review["cohort"]["attendance_so_far_pct"])

    def test_sources_offline(self):
        script = SCRIPTS / "sources.py"
        data = self.write("hits.json", {"results": [{"url": self.seed["url"]}]})
        dest = self.out / "candidates.json"
        run(script, "parallel-file", data, dest)
        self.assertEqual(len(json.loads(dest.read_text(encoding="utf8"))), 1)
        self.assertIn(
            "--allow-billable",
            run(script, "parallel", "test", self.out / "unused.json", success=False),
        )
