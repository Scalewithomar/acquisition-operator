"""End-to-end pre-sales acceptance checks without external calls."""

from pathlib import Path
import json, sys, tempfile, unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/acquisition-operator/scripts"))
from engine.presales import execute, select_project
from engine.core import now
from engine.public_page import load_html


class Execution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.out = self.work / "output"
        self.project = self.work / "active"
        self.project.mkdir()
        self.business = json.loads((ROOT / "examples/business.json").read_text())
        self.business.update(fictional=False, priority=3)
        self.row = json.loads((ROOT / "examples/seeds.json").read_text())[0]
        self.page = '<title>Paper Kite Supply</title> Our public business channel for packaging quotes and supplies. <a href="mailto:sales@paper-kite.example.org">Contact us</a>'
        self.save("business", self.business)
        self.save("seeds", [self.row])

    def save(self, k, v):
        (self.project / (k + ".json")).write_text(json.dumps(v))

    def live(self):
        with patch(
            "engine.public_page.load_html", return_value=(self.row["url"], self.page)
        ):
            return execute(self.work, self.out, True)

    def test_project_and_artifacts(self):
        (self.work / "business.json").write_text('{"priority":1}')
        self.assertEqual(select_project(self.work), self.project / "business.json")
        r = self.live()
        self.assertEqual(r["scenario"]["reached_accounts"], 100)
        self.assertEqual(r["actual"]["drafts"], 1)
        self.assertEqual(r["actual"]["messages_sent"], 0)
        for f in ("review.json", "tasks.json", "queue.csv", "report.html"):
            self.assertTrue((self.out / f).is_file())
        with self.assertRaises(ValueError):
            self.live()

    def test_no_live_no_claim(self):
        r = execute(self.work, self.out)
        self.assertEqual(r["actual"]["drafts"], 0)
        self.assertEqual(r["actual"]["pages_read"], 0)

    def test_missing_channel(self):
        del self.row["email"]
        self.save("seeds", [self.row])
        self.assertEqual(self.live()["actual"]["email_matches"], 1)

    def test_host_excerpt(self):
        self.business.update(pages="pages.json")
        self.save("business", self.business)
        self.save(
            "pages",
            [
                dict(
                    id=self.row["id"],
                    date=now().date().isoformat(),
                    url=self.row["url"],
                    text="Our public packaging quote requests are reviewed at sales@paper-kite.example.org",
                )
            ],
        )
        r = execute(self.work, self.out)
        self.assertEqual(r["actual"]["matched_organizations"], 1)

    def test_stop_duplicate(self):
        self.save("seeds", [self.row, dict(self.row, id="ALT", stop=True)])
        result = self.live()
        self.assertEqual(result["actual"]["stages"], {"blocked": 2})
        self.assertEqual(result["actual"]["drafts"], 0)
        self.assertEqual(json.loads((self.out / "tasks.json").read_text()), [])

    def test_crm_and_dnd(self):
        self.business.update(crm="record.json")
        self.save("business", self.business)
        self.save("record", [dict(email=self.row["email"], dnd=True)])
        self.assertEqual(self.live()["actual"]["stages"], {"blocked": 1})

    def test_never_fetch_demo_or_internal_urls(self):
        self.business["fictional"] = True
        self.save("business", self.business)
        with self.assertRaises(ValueError):
            self.live()
        for bad in ("https://127.0.0.1", "http://example.org", "https://thing.local"):
            with self.assertRaises(ValueError):
                load_html(bad)

    def test_unreachable(self):
        with patch("engine.public_page.load_html", side_effect=TimeoutError()):
            result = execute(self.work, self.out, True)
        self.assertEqual(result["actual"]["stages"], {"hold": 1})
        self.assertEqual(result["actual"]["phone_matches"], 0)

    def test_forecast_prints_numbers(self):
        import subprocess

        def cli(*args):
            return json.loads(
                subprocess.check_output(
                    [sys.executable, "-B", str(ROOT / "ao.py"), *args]
                )
            )

        cli("init", self.out, "--case", "saas")
        result = cli("run", self.out, "forecast-revenue")
        self.assertEqual(result["summary"]["numbers"]["required"], [300, 120, 24])
        self.assertIn("300 trials", Path(result["report"]).read_text())

    @patch.dict("os.environ", AO_SHEET_ID="exampleSheet", AO_SHEETS_TOKEN="test-only")
    @patch("engine.sheet_reader.http.client.HTTPSConnection")
    def test_sheets_to_review(self, conn):
        cols = [
            "id",
            "url",
            "name",
            "kind",
            "fact",
            "question",
            "email",
            "fit_confirmed",
        ]
        mock = conn.return_value
        res = mock.getresponse.return_value
        res.status = 200
        res.read.side_effect = [
            json.dumps({"values": [cols, [self.row[k] for k in cols]]}).encode(),
            json.dumps(
                {"values": [["email", "dnd"], [self.row["email"], "TRUE"]]}
            ).encode(),
        ]
        r = execute(
            self.work, self.out, sheet_range="Accounts!A1:H51", crm_range="CRM!A1:B50"
        )
        self.assertEqual(r["actual"]["stages"], {"blocked": 1})
        self.assertEqual(mock.request.call_count, 2)
        self.assertEqual(mock.request.call_args.args[0], "GET")
        self.assertNotIn("test-only", (self.out / "review.json").read_text())

    @patch.dict("os.environ", AO_SHEET_ID="exampleSheet", AO_SHEETS_TOKEN="test-only")
    @patch("engine.sheet_reader.http.client.HTTPSConnection")
    def test_sheet_failure_no_silent_fallback(self, conn):
        for code in [302, 403]:
            conn.return_value.getresponse.return_value.status = code
            with self.assertRaisesRegex(ValueError, str(code)):
                execute(self.work, self.out, sheet_range="Accounts!A1:H51")
        self.assertFalse(self.out.exists())
