import unittest, tempfile, sys, json, threading, os, time
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/acquisition-operator/scripts"))
from engine.core import CASES, analyze, sample, read, write, assess
from engine.catalog import ROLES, ROUTES, MODES, route
from engine.team import run, preflight, workspace, note, memory
from engine.ingest import preview, apply
from engine.dashboard import render
from engine.provider import endpoint


class MockServer(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        data = json.loads(req["messages"][-1]["content"])
        with self.server.lock:
            self.server.active += 1
            self.server.peak = max(self.server.peak, self.server.active)
            self.server.events.append(
                (self.path, data["prior_stages"], data["history"])
            )
        time.sleep(0.035)
        answer = dict(
            finding="Fictional result",
            deliverable="Prepare a small test",
            risk="Limited evidence",
            next="Review in seven days",
            evidence_ids=["FAKE"] if self.server.bad else [],
            hold=False,
        )
        body = dict(message=dict(content=json.dumps(answer)))
        if self.path.endswith("completions"):
            body = dict(choices=[body])
        raw = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        with self.server.lock:
            self.server.active -= 1
        self.wfile.write(raw)


class VersionThree(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = workspace(Path(tmp.name) / "one", True)
        self.brief = sample("saas")
        write(self.root / "brief.json", self.brief)

    def config(self, **kw):
        opt = dict(
            command="run-team",
            mode="consultant",
            provider="offline",
            model="fake",
            level=2,
            max_calls=10,
            workers=3,
            max_tokens=500,
            allow_remote=False,
            autonomous=False,
        )
        return preflight(self.brief, **dict(opt, **kw))

    def server(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), MockServer)
        srv.lock = threading.Lock()
        srv.bad = False
        srv.events = []
        srv.peak = srv.active = 0
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return srv

    def test_registry(self):
        self.assertEqual(len(CASES), 15)
        self.assertEqual(len(ROLES), 30)
        self.assertEqual(len(ROUTES), 26)
        self.assertCountEqual(sum(route("full-team"), []), list(ROLES))
        for mode in MODES:
            for cmd in ROUTES:
                for case in CASES:
                    keys = sum(route(cmd, mode, case), [])
                    self.assertTrue(set(keys) <= set(ROLES))
                    self.assertEqual(len(keys), len(set(keys)))

    def test_all_cases(self):
        for case in CASES:
            a = analyze(sample(case))
            low, base, high = a["scenarios"].values()
            self.assertGreaterEqual(low["entry_needed"], base["entry_needed"])
            self.assertLessEqual(high["entry_needed"], base["entry_needed"])
            self.assertTrue(a["checks"])
        self.assertEqual(
            analyze(sample("marketplace"))["scenarios"]["base"]["value_at_target"], 720
        )

    def test_all_commands(self):
        for cmd in ROUTES:
            folder, result = run(self.root, self.brief, self.config(command=cmd))
            self.assertTrue((folder / "report.md").is_file())
            self.assertEqual(result["calls"], 0)

    def test_learning_and_coach(self):
        note(self.root, "attempt", "My first answer")
        for mode in ("learning", "coach"):
            folder, result = run(self.root, self.brief, self.config(mode=mode))
            self.assertFalse((folder / "analysis.json").exists())
            if mode == "coach":
                self.assertIn("My first answer", (folder / "report.md").read_text())

    def test_approval(self):
        for kwargs in [
            dict(level=1),
            dict(max_calls=1, provider="ollama"),
            dict(mode="autonomous"),
            dict(mode="autonomous", level=4),
        ]:
            with self.assertRaises(ValueError):
                self.config(**kwargs)
        run(
            self.root,
            self.brief,
            self.config(mode="autonomous", autonomous=True, level=4),
        )
        self.assertEqual(memory(self.root)["events"][-1]["kind"], "experiment")

    def test_isolation(self):
        second = workspace(self.root.parent / "two", True)
        note(second, "result", "test")
        self.assertEqual(memory(self.root)["events"], [])
        with self.assertRaises(FileExistsError):
            workspace(second, True)

    def test_cohorts_and_backup(self):
        f = ROOT / "examples/cohorts.csv"
        self.assertEqual(
            analyze(preview(self.root, f))["observed_cohorts"][1]["rate2_pct"], 20
        )
        with self.assertRaises(ValueError):
            apply(self.root, f, False)
        self.assertEqual(read(self.root / "brief.json"), self.brief)
        out = apply(self.root, f, True)
        self.assertEqual(read(self.root / out["backup"]), self.brief)
        with self.assertRaises(ValueError):
            preview(self.root, f)

    def test_invalid_data(self):
        for field, value in [
            ("rate1", 0),
            ("target", 1.5),
            ("available", True),
            ("price", float("nan")),
        ]:
            b = sample("agency")
            b["inputs"][field] = value
            with self.assertRaises(ValueError):
                analyze(b)
        b = sample("agency")
        b["api_key"] = "unexpected"
        with self.assertRaises(ValueError):
            analyze(b)

    def test_assessment(self):
        scores = read(ROOT / "examples/reviewer.json")
        self.assertEqual(assess(scores)["score"], 70)
        for x in scores.values():
            x["rating"] = 4
        self.assertEqual(assess(scores)["score"], 100)
        scores["offer"]["evidence"] = ""
        with self.assertRaises(ValueError):
            assess(scores)

    def test_guard(self):
        with patch.dict(os.environ, AO_BASE_URL="http://example.org/v1"):
            with self.assertRaises(ValueError):
                endpoint("compatible")
        with patch.dict(os.environ, AO_BASE_URL="https://example.org/v1"):
            with self.assertRaises(ValueError):
                self.config(provider="compatible")

    def test_model_protocols_and_barriers(self):
        srv = self.server()
        note(self.root, "decision", "Test approved")
        for provider, suffix in (
            ("ollama", "/api/chat"),
            ("compatible", "/chat/completions"),
        ):
            srv.events.clear()
            with patch.dict(
                os.environ, AO_BASE_URL=f"http://127.0.0.1:{srv.server_port}"
            ):
                folder, result = run(
                    self.root, self.brief, self.config(provider=provider)
                )
            self.assertEqual(result["calls"], 9)
            self.assertTrue(all(x[0] == suffix for x in srv.events))
            self.assertGreater(srv.peak, 1)
            self.assertLessEqual(srv.peak, 3)
            self.assertEqual(list(srv.events[1][1]), ["business"])
            self.assertIn("critic", srv.events[-1][1])
            self.assertEqual(srv.events[-1][2]["events"][0]["message"], "Test approved")

    def test_reject_false_citations(self):
        srv = self.server()
        srv.bad = True
        with patch.dict(os.environ, AO_BASE_URL=f"http://127.0.0.1:{srv.server_port}"):
            with self.assertRaisesRegex(ValueError, "Unknown evidence"):
                run(self.root, self.brief, self.config(provider="compatible"))
        self.assertEqual(len(srv.events), 1)
        self.assertIsNone(memory(self.root)["last_run"])
        self.assertEqual(len(list((self.root / "runs").glob("*/failure.json"))), 1)

    def test_dashboard(self):
        self.assertEqual(
            render().strip(), (ROOT / "student-lab.html").read_text().strip()
        )
        self.brief["name"] = "</script><i>test"
        self.assertNotIn(self.brief["name"], render(self.root, self.brief))
