"""MCK-419: manual-edit-cycle responses must not return subprocess error text."""
import subprocess
import unittest
from unittest.mock import MagicMock, patch


class ManualEditAdminErrorTests(unittest.TestCase):
    def setUp(self):
        import app
        import manual_edit_cycle
        self.app = app
        self.cycle = manual_edit_cycle
        app.app.config["TESTING"] = True
        app.limiter.reset()
        self.client = app.app.test_client()
        with self.client.session_transaction() as s:
            s["logged_in"] = True

    def request_all(self, report):
        m = self.app
        db = MagicMock()
        db.get_metadata.return_value = None
        with patch.object(m, "DatabaseManager", return_value=db), \
             patch.object(m, "_session_admin_email", return_value="fake-admin@example.invalid"), \
             patch.object(self.cycle, "pending_edit_count", return_value=0), \
             patch.object(self.cycle, "load_last_cycle_report", return_value=report), \
             patch.object(self.cycle, "run_manual_edit_cycle", return_value=report):
            responses = [
                self.client.get("/api/manual-edit-cycle/status"),
                self.client.post("/api/manual-edit-cycle/run", json={"dry_run": True}),
                self.client.get("/api/scheduler/status"),
            ]
        for r in responses:
            self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        status, run, scheduler = [r.get_json() for r in responses]
        return status["last_report"], run, scheduler["manual_edit_cycle"]["last_report"]

    def test_subprocess_error_is_generic_in_run_and_saved_status(self):
        secret = "fake internal detail /tmp/fake-db"
        proc = subprocess.CompletedProcess([], 1, stdout="", stderr=secret)
        with patch.dict("os.environ", {"DATABASE_URL": "postgresql://fake"}), \
             patch("subprocess.run", return_value=proc), \
             self.assertLogs(self.cycle.logger, level="ERROR") as logs:
            pull = self.cycle.pull_affected_papers("fake.db", [1])
        self.assertIn(secret, "\n".join(logs.output))
        report = {"status": "dry_run", "pull_summary": pull}
        for response in self.request_all(report):
            self.assertNotIn(secret, str(response))
            self.assertEqual(response["pull_summary"]["error"], self.app.GENERIC_SERVER_ERROR)
            self.assertEqual(response["pull_summary"]["returncode"], 1)
        self.assertEqual(report["pull_summary"]["error"], secret)

    def test_successful_and_empty_reports_are_unchanged(self):
        for report in (None, {"status": "completed", "pull_summary": {"pulled": 1, "skipped": False}}):
            self.assertEqual(self.request_all(report), (report, report, report))
