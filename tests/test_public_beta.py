#!/usr/bin/env python3
"""Author-authorized experimental beta must remain distinct from formal acceptance."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import chengfo  # noqa: E402


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


class PublicBetaTests(unittest.TestCase):
    def test_author_layer_is_structurally_complete_without_formal_acceptance(self):
        local = load("local-completion-summary.json")
        self.assertTrue(local["publish_authorized_by_project_owner"])
        self.assertFalse(local["formal_expert_signatures_required_before_public_beta"])
        self.assertFalse(local["formal_acceptance_or_professional_certification_claimed"])
        self.assertEqual(local["draft_teaching_supplements_structurally_valid"], 9)
        self.assertEqual(local["source_gap_briefs_structurally_valid"], 3)
        self.assertEqual(local["new_authored_exercises_total"], 91)
        self.assertEqual(local["expert_decision_questions_total"], 128)
        self.assertTrue(local["all_author_side_files_structurally_valid"])
        self.assertEqual(local["limited_internal_draft_modules"], 9)
        self.assertEqual(local["blocked_source_modules"], 3)
        self.assertEqual(local["draft_course_units"], 10)
        self.assertEqual(local["author_listed_course_objectives"], 37)
        self.assertEqual(local["modules_accepted_complete"], 0)
        self.assertEqual(local["release_decision"], "blocked")
        self.assertFalse(local["v05_complete"])
        self.assertFalse(local["release_authorized"])
        for key in ("real_expert_signatures_recorded", "real_model_runs",
                    "real_human_semantic_ratings", "real_learner_activity_total",
                    "rights_project_cleared"):
            self.assertEqual(local[key], 0, key)
        self.assertFalse(local["external_action_performed_by_build"])
        self.assertEqual(local["issues"], [])

    def test_beta_readiness_authorizes_only_unreviewed_public_testing(self):
        beta = load("public-beta-readiness.json")
        self.assertTrue(beta["public_beta_ready"])
        self.assertTrue(beta["owner_authorization_observed"])
        self.assertEqual(beta["decision"], "ready_for_owner_github_upload")
        self.assertEqual(beta["status"], "author_side_experimental_beta_ready_for_owner_upload")
        self.assertEqual(beta["formal_curriculum_release_decision_unchanged"], "blocked")
        self.assertFalse(beta["formal_release_blocks_this_experimental_beta"])
        self.assertTrue(beta["external_only_tasks_are_optional_evidence_improvements_not_publish_gate"])
        self.assertEqual(beta["kept_truthful"]["modules_accepted_formally"], 0)
        self.assertEqual(beta["issues"], [])
        claims = " ".join(beta["not_claimed"]).lower()
        for phrase in ("formal v0.5", "professional expert", "rights clearance",
                       "real model", "real learner outcomes"):
            self.assertIn(phrase, claims)

    def test_truth_tables_and_summary_separate_beta_readiness_from_blocked_release(self):
        beta = load("public-beta-readiness.json")
        summary = load("package-summary.json")
        v05 = load("v05-project-truth-table.json")
        self.assertEqual(summary["status"], "author_side_public_beta_candidate_ready_for_owner_upload")
        self.assertEqual(summary["release_decision"], "blocked")
        self.assertFalse(summary["v05_complete"])
        self.assertTrue(summary["public_beta"]["ready_for_owner_github_upload"])
        self.assertEqual(summary["public_beta"]["decision"], beta["decision"])
        self.assertEqual(summary["public_beta"]["new_authored_exercises"], 91)
        self.assertEqual(summary["public_beta"]["expert_decision_questions"], 128)
        self.assertFalse(summary["external_action_performed_by_build"])
        self.assertEqual(v05["overall"]["release_decision"], "blocked")
        self.assertFalse(v05["overall"]["v05_complete"])
        self.assertEqual(v05["counts"]["limited_internal_draft_modules"], 9)
        self.assertEqual(v05["counts"]["blocked_source_modules"], 3)
        self.assertEqual(v05["counts"]["modules_accepted_complete"], 0)
        self.assertEqual(load("release-decision.json")["decision"], "blocked")
        matrix = load("acceptance-matrix.json")
        self.assertEqual(matrix["counts"]["items"], 14)
        self.assertEqual(matrix["counts"]["accepted"], 0)

    def test_public_beta_cli_emits_readiness_without_overclaiming_and_writes_no_files(self):
        ws = Path(os.environ.get("CHENGFO_WORKSPACE", "/Users/ray/Documents")).expanduser().resolve()
        if not ws.is_dir():
            self.skipTest(f"workspace fixture not supplied: {ws}")
        before = {p.relative_to(ROOT): p.read_bytes() for p in (ROOT / "data").glob("*.json")}
        buf = StringIO()
        with redirect_stdout(buf):
            status = chengfo.main(["public-beta", "--workspace", str(ws)])
        self.assertEqual(status, 0)
        result = json.loads(buf.getvalue())
        self.assertTrue(result["public_beta_ready"])
        self.assertTrue(result["owner_authorization_observed"])
        self.assertEqual(result["decision"], "ready_for_owner_github_upload")
        self.assertEqual(result["draft_author_supplements_structurally_valid"], 9)
        self.assertEqual(result["source_gap_briefs_structurally_valid"], 3)
        self.assertEqual(result["modules_accepted_formally"], 0)
        self.assertEqual(result["formal_release_decision"], "blocked")
        self.assertFalse(result["formal_v05_complete"])
        self.assertFalse(result["external_action_performed_by_build"])
        after = {p.relative_to(ROOT): p.read_bytes() for p in (ROOT / "data").glob("*.json")}
        self.assertEqual(before, after)

    def test_public_beta_guide_and_release_notes_exist_and_state_unreviewed_status(self):
        guide = (ROOT / "docs/GITHUB-BETA-TESTER-GUIDE.md").read_text(encoding="utf-8")
        release = (ROOT / "PUBLIC-BETA-RELEASE.md").read_text(encoding="utf-8")
        for phrase in ("免费", "未审定", "实验", "反馈"):
            self.assertIn(phrase, guide)
            self.assertIn(phrase, release)
        self.assertIn("blocked", release)
        self.assertIn("不是", guide)

    def test_public_markdown_relative_links_resolve(self):
        import re
        import urllib.parse

        pattern = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
        broken = []
        for md in sorted(ROOT.rglob("*.md")):
            rel_md = md.relative_to(ROOT)
            if any(part in {".git", "__pycache__"} for part in rel_md.parts):
                continue
            text = md.read_text(encoding="utf-8")
            # Example URLs inside fenced code blocks are not clickable links.
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for match in pattern.finditer(text):
                target = match.group(1).strip("<>")
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path_part = urllib.parse.unquote(target.split("#", 1)[0])
                if not path_part:
                    continue
                if not (md.parent / path_part).exists():
                    broken.append(f"{rel_md}: {target}")
        self.assertEqual(broken, [])

    def test_reader_check_runs_without_author_workspace_or_writes(self):
        guide = (ROOT / "docs/GITHUB-BETA-TESTER-GUIDE.md").read_text(encoding="utf-8")
        self.assertIn("reader-check", guide)
        buf = StringIO()
        with redirect_stdout(buf):
            status = chengfo.main(["reader-check"])
        self.assertEqual(status, 0)
        result = json.loads(buf.getvalue())
        self.assertTrue(result["ok"])
        self.assertFalse(result["requires_workspace"])
        self.assertFalse(result["writes_files"])
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["formal_release"], {
            "release_decision": "blocked", "v05_complete": False, "release_authorized": False,
        })
        self.assertEqual(result["reader_counts"]["modules_accepted_complete"], 0)
        manifest = load("manifest.json")
        self.assertEqual(result["manifest"]["entries_checked"], manifest["file_count"])
        self.assertIn("PUBLIC-BETA-RELEASE.md", {r["path"] for r in manifest["files"]})
        self.assertEqual(result["manifest"]["manifest_sha256"],
                         chengfo.common.sha256_file(ROOT / "data" / "manifest.json"))

        # A bogus author workspace must not matter for the community-side check.
        env = dict(os.environ)
        env["CHENGFO_WORKSPACE"] = "/nonexistent/chengfo-workspace"
        before = {p.relative_to(ROOT): p.read_bytes() for p in ROOT.rglob("*") if p.is_file()}
        proc = subprocess.run(
            [sys.executable, str(ROOT / "chengfo.py"), "reader-check"],
            cwd=str(ROOT), env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(json.loads(proc.stdout)["ok"])
        after = {p.relative_to(ROOT): p.read_bytes() for p in ROOT.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_reader_check_detects_tampered_static_file(self):
        import shutil
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            dst = Path(td) / "package"
            shutil.copytree(
                ROOT, dst,
                ignore=shutil.ignore_patterns("results", "__pycache__", "*.pyc", ".git", "*.zip", ".DS_Store"),
            )
            readme = dst / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8") + "\nchanged\n", encoding="utf-8")
            tampered = chengfo.reader_check(dst)
            self.assertFalse(tampered["ok"])
            self.assertTrue(any("README.md" in issue for issue in tampered["issues"]))


if __name__ == "__main__":
    unittest.main()
