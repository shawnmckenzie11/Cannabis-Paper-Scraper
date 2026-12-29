"""MCK-385: derive and show the abstract-only flag to signed-in users."""
import json
import os
import shutil
import subprocess
import unittest
from unittest.mock import MagicMock, patch

import content_tiers
from tests.test_drawer_xss import INDEX, extract_function


class AbstractOnlyFlagTests(unittest.TestCase):
    def test_source_tier_follows_text_actually_read(self):
        cases = {
            "maude-2.7.0": "abstract_only",
            "maude-2.7.row4": "abstract_only",
            "heuristic-1.0.0": "abstract_only",
            "llm-reclassify-2.2.0": "abstract_reclassify",
            "llm-pdf-reclassify-2.1.0": "pdf_extracted",
            "maude-pdf-2.7.0": "pdf_extracted",
            "maude-ft-2.7.0": "unknown",
            "maude-fulltext-2.6.0": "unknown",
            "heuristic-reclassify-1.0.0": "unknown",
            "maude-2.5.0": "unknown",
            "": "unknown",
            None: "unknown",
        }
        for version, expected in cases.items():
            with self.subTest(version=version):
                row = {"classifier_version": version, "full_text_link": "https://example.com/p.pdf"}
                self.assertEqual(content_tiers.paper_source_tier(row), expected)

    def test_apis_expose_tier_only_to_signed_in_users(self):
        import app as m
        m.app.config["TESTING"] = True
        m.limiter.reset()
        client = m.app.test_client()
        db = MagicMock()

        def paper():
            return {"id": 1, "title": "Cannabis study", "classifier_version": "maude-2.7.0",
                    "date_harvested": None}

        db.get_paper.side_effect = lambda _id: paper()
        db.search_papers.side_effect = lambda *a, **k: ([paper()], 1) if k.get("include_total") else [paper()]
        db.get_metadata.return_value = None
        with patch.object(m, "DatabaseManager", return_value=db):
            with client.session_transaction() as s:
                s["logged_in"] = True
            r = client.get("/api/papers/1")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.get_json()["paper"]["source_tier"], "abstract_only")
            r = client.get("/api/search")
            self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
            self.assertEqual(r.get_json()["papers"][0]["source_tier"], "abstract_only")

            with client.session_transaction() as s:
                s.clear()
            for path in ("/api/papers/1", "/api/search"):
                r = client.get(path)
                self.assertNotIn("source_tier", r.get_data(as_text=True))
                self.assertNotIn("maude-2.7.0", r.get_data(as_text=True))

    def test_guest_shaping_removes_tier(self):
        import app as m
        p = {"id": 1, "title": "T", "source_tier": "abstract_only", "classifier_version": "maude-2.7.0"}
        self.assertNotIn("source_tier", m._guest_shape("api_get_paper", {"paper": p})["paper"])
        self.assertNotIn("source_tier", m._guest_shape("api_search", {"papers": [p]})["papers"][0])

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_drawer_flag_updates_between_papers(self):
        with open(INDEX, encoding="utf-8") as f:
            html = f.read()
        src = extract_function(html, "renderDrawer")
        start = src.index('const abstractOnlyFlag')
        end = src.index('document.getElementById("drawer-citations")', start)
        block = src[start:end]
        js = """
const el = { hidden: true };
const document = { getElementById: () => el };
function run(IS_LOGGED_IN, tiers) {
  return tiers.map(t => { const paper = {source_tier: t};
    BLOCK
    return el.hidden;
  });
}
const tiers = ["abstract_only", "pdf_extracted", "abstract_reclassify", "unknown", undefined, "<img onerror=alert(1)>"];
console.log(JSON.stringify([run(true, tiers), run(false, tiers)]));
""".replace("BLOCK", block)
        out = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(json.loads(out.stdout), [
            [False, True, False, True, True, True],
            [True, True, True, True, True, True],
        ])
