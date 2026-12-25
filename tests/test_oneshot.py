#!/usr/bin/env python3
"""Offline regression tests for the one-shot local consolidation.

These tests protect three properties: local work is actually consolidated;
missing real-world evidence stays zero/blocked; tampering with those labels is
rejected.  No test calls a model, contacts a person, or writes generated data.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _path in (str(ROOT), str(ROOT / "scripts")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import chengfo  # noqa: E402


def load_all_data():
    out = {}
    for path in sorted((ROOT / "data").glob("*.json")):
        if path.name == "manifest.json":
            continue
        out[path.name] = json.loads(path.read_text(encoding="utf-8"))
    return out


class OneShotConsolidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_all_data()
        cls.ledger = cls.data["oneshot-local-work-ledger.json"]
        cls.qa = cls.data["oneshot-qa-trace-audit.json"]
        cls.safety = cls.data["oneshot-safety-contract.json"]
        cls.owner = cls.data["oneshot-owner-action-pack.json"]

    def test_all_recomputed_boundaries_hold_on_current_generated_data(self):
        workspace = Path(os.environ.get("CHENGFO_WORKSPACE", ROOT.parent)).expanduser().resolve()
        self.assertEqual(chengfo.build_invariants(workspace, self.data, {"ok": True}), [])
        self.assertEqual(self.ledger["overall"]["release_decision"], "blocked")
        self.assertFalse(self.ledger["overall"]["v05_or_v06_complete"])
        self.assertEqual(self.ledger["overall"]["accepted_modules"], 0)
        self.assertEqual(self.ledger["overall"]["external_actions_taken"], 0)
        self.assertFalse(self.ledger["overall"]["real_world_evidence_changed"])

    def test_unified_rights_is_observation_only_and_does_not_merge_clearance(self):
        rights = self.data["oneshot-source-rights-unified.json"]
        self.assertEqual(rights["counts"], {
            "sources_total": 26, "legacy_m4_10_sources": 20, "v05_new_witness_sources": 6,
            "project_cleared": 0, "verified_authorization_records": 0,
        })
        rows = rights["rows"]
        self.assertEqual(len(rows), 26)
        self.assertEqual(len({r.get("observation_id", r.get("source_id")) for r in rows}), 26)
        self.assertTrue(all(r["project_cleared"] is False for r in rows))
        self.assertTrue(all(r["verified_authorization_record"] is False for r in rows))
        for r in rows:
            observations = (r["rights_basis_observed"] if r["registry"] == "m4_10_rights_dockets"
                            else r["rights_observations"])
            self.assertIsInstance(observations, list)
            self.assertTrue(r.get("rights_observation_is_not_clearance"))
            self.assertTrue(r["required_receipt"])
        self.assertTrue(all(r["rights_observation_is_not_clearance"] for r in rows))
        self.assertTrue(all(all(v != "cleared" for v in r["use_gate_status"].values()) for r in rows))
        self.assertTrue(any("not a project license determination" in b for b in rights["boundaries"]))
        self.assertTrue(any("No source is cleared" in b for b in rights["boundaries"]))

    def test_all_twelve_modules_keep_author_drafts_distinct_from_acceptable_course(self):
        t = self.data["oneshot-module-tracker.json"]
        self.assertEqual(t["counts"], {"modules_total": 12, "limited_internal_draft": 9,
                                       "blocked_source": 3, "accepted": 0})
        self.assertEqual(len(t["rows"]), 12)
        self.assertEqual({r["module_id"] for r in t["rows"] if r["current_local_state"] == "blocked_source_no_course_draft"},
                         {"T3-L2", "T3-L3", "T4-L3"})
        for r in t["rows"]:
            self.assertFalse(r["accepted"])
            self.assertFalse(r["external_evidence_received"])
            self.assertEqual(len(r["draft_unit_ids"]) > 0,
                             r["current_local_state"] == "limited_internal_draft_not_for_learners")
            self.assertFalse(r["v05_complete"])
        path = self.data["oneshot-course-path.json"]
        self.assertEqual(path["counts"]["nodes"], 12)
        self.assertEqual(path["counts"]["available_units"], 10)
        self.assertEqual(path["counts"]["unresolved_evidence_ids"], 0)
        self.assertEqual(path["counts"]["unique_evidence_ids_used"], 28)
        self.assertEqual([(e["from"], e["to"]) for e in path["hard_text_edges_only"]], [("T2-L2", "T2-L3")])
        self.assertTrue(all(not n["accepted"] for n in path["nodes"]))

    def test_qa_trace_audit_is_mechanical_not_real_evaluation(self):
        c = self.qa["counts"]
        self.assertEqual(c["total_items"], 52)
        self.assertEqual(c["legacy_benchmark_items"] + c["v05_course_assessment_items"], 52)
        self.assertEqual((c["old_evidence_reference_uses_checked"], c["new_evidence_reference_uses_checked"]), (85, 31))
        self.assertEqual((c["old_unresolved_evidence_ids"], c["new_unresolved_evidence_ids"]), (0, 0))
        self.assertEqual(c["author_fabricated_controls_labeled"], 6)
        self.assertEqual(c["safety_boundary_prompts"], 6)
        self.assertEqual(c["expert_reviewed_items"], 0)
        self.assertEqual((c["real_model_runs"], c["real_human_semantic_ratings"]), (0, 0))
        self.assertEqual(c["mechanical_synthetic_probes_passed"], 9)
        self.assertEqual(c["mechanical_semantic_verdicts"], 0)
        self.assertEqual(len(self.qa["legacy_fabricated_control_ids"]), 6)
        self.assertTrue(all(i.startswith("M411-FAB-") for i in self.qa["legacy_fabricated_control_ids"]))
        p = self.qa["mechanical_probe_recheck"]
        self.assertTrue(p["all_expectations_met"])
        self.assertEqual(p["probe_count"], 9)
        self.assertFalse(p["is_real_model_output"])
        self.assertEqual((p["real_model_runs"], p["real_human_semantic_ratings"]), (0, 0))
        self.assertEqual(p["semantic_scores_produced"], 0)
        self.assertTrue(all(r["synthetic_probe"] and not r["is_real_model_output"] and r["semantic_verdict"] is None
                            for r in p["rows"]))

    def test_safety_contract_is_six_unapproved_author_drafts(self):
        s = self.safety
        self.assertEqual(s["counts"], {"domains": 6, "author_draft_rules": 6,
                                       "professionally_approved": 0, "real_service_records": 0})
        self.assertFalse(s["automated_classifier"])
        self.assertFalse(s["crisis_detection_accuracy_claimed"])
        self.assertEqual(s["professional_signoffs"], 0)
        self.assertEqual(len(s["rows"]), 6)
        for r in s["rows"]:
            self.assertTrue(r["requires_professional_validation"])
            self.assertFalse(r["clinically_approved"])
            self.assertFalse(r["expert_signed"])
            self.assertFalse(r["real_case_tested"])

    def test_owner_pack_is_complete_editable_drafts_but_never_sent_or_approved(self):
        c = self.owner["counts"]
        self.assertEqual((c["external_gates"], c["user_decisions_referenced"]), (11, 6))
        self.assertEqual((c["received_or_sent"], c["approved"], c["messages_ready_for_user_edit_only"]), (0, 0, 11))
        self.assertEqual((c["inherited_blank_forms"], len(self.owner["user_decisions_awaiting"])), (24, 6))
        self.assertEqual(len({g["gate_id"] for g in self.owner["gates"]}), 11)
        for g in self.owner["gates"]:
            self.assertEqual(g["status"], "not_received_not_sent")
            self.assertEqual(g["verified_external_evidence_records"], 0)
            self.assertFalse(g["approval_received"])
            self.assertFalse(g["budget_committed"])
            self.assertFalse(g["legacy_template_sent"])
            self.assertTrue(g["artifact_requirements"])
            self.assertTrue(g["current_materials_to_attach_after_authorization"])
            message = g["fresh_copyable_message"]
            self.assertEqual(message["status"], "author_draft_not_sent_requires_recipient_and_user_approval")
            self.assertIn("[待用户授权后发送]", message["subject"])
            self.assertIn(g["gate_id"], message["subject"])
            msg = message["body"]
            self.assertIn("[收件人称谓]", msg)
            self.assertIn(g["gate_id"], msg)
            self.assertIn("具体版本、文件哈希、审阅范围", msg)
            self.assertNotIn("\\n", msg, "editable message contains literal backslash-n escapes")
            self.assertNotIn("```", msg)
            self.assertIn("\n\n", msg)
            self.assertNotIn("已发送：", msg)
            self.assertTrue(any("联系" in p for p in message["placeholders_remaining"]))
        register = self.owner["receipt_register"]
        self.assertTrue(set(register["required_metadata"]) >= {
            "received_at", "submitted_by", "original_artifact_path", "sha256",
            "signature_or_identity_check", "scope_and_version", "reviewer", "verification_result"})
        self.assertEqual(register["real_completed_entries_inherited"], 0)
        self.assertTrue(register["must_not_paste_sensitive_raw_data_into_public_forms"])
        self.assertTrue(all(not d["approval_received"] for d in self.owner["user_decisions_awaiting"]))

    def test_predecessor_baseline_and_recheck_are_bound_to_the_same_bytes(self):
        b = self.data["predecessor-baseline.json"]
        r = self.data["predecessor-recheck.json"]
        self.assertTrue(r["ok"])
        self.assertEqual(r["expected_candidate_tree_sha256"], r["actual_candidate_tree_sha256"])
        self.assertEqual(r["expected_zip_sha256"], r["actual_zip_sha256"])
        self.assertEqual(r["file_count"], b["candidate_tree"]["file_count"])
        self.assertTrue(r["expected_zip_sha256"])
        self.assertTrue(r["expected_candidate_tree_sha256"])

    def test_report_links_exist_and_newline_fix_holds_in_rendered_docs(self):
        report = (ROOT / "docs/REPORT-ONE-SHOT.md").read_text(encoding="utf-8")
        for required in ["整项验收 0", "blocked", "不是最终验收通过", "26 / 0 / 0", "9 / 3 / 0"]:
            self.assertIn(required, report)
        for rel in ["docs/REPORT-ONE-SHOT.md", "docs/TRUTH-TABLE-ONE-SHOT.md", "docs/OWNER-ACTION-PACK.md",
                    "docs/GAP-REMEDIATION-ONE-SHOT.md", "docs/MODULE-CLOSURE-TRACKER.md",
                    "docs/SOURCE-RIGHTS-AUDIT-ONE-SHOT.md"]:
            self.assertTrue((ROOT / rel).is_file(), rel)
        owner = (ROOT / "docs/OWNER-ACTION-PACK.md").read_text(encoding="utf-8")
        self.assertEqual(owner.count("```"), 22)
        self.assertNotIn("\\n", owner)

    def test_tampered_state_or_real_world_upgrade_is_rejected(self):
        cases = [
            ("project clearance invented", lambda d: d["oneshot-source-rights-unified.json"]["rows"][0].__setitem__("project_cleared", True), "rights audit"),
            ("acceptance upgraded", lambda d: d["oneshot-acceptance-remediation.json"]["rows"][0].__setitem__("accepted", True), "acceptance matrix"),
            ("module accepted", lambda d: d["oneshot-module-tracker.json"]["rows"][0].__setitem__("accepted", True), "module tracker"),
            ("unverified course evidence", lambda d: d["oneshot-course-path.json"]["counts"].__setitem__("unresolved_evidence_ids", 1), "course path"),
            ("synthetic presented as real model", lambda d: d["oneshot-qa-trace-audit.json"]["mechanical_probe_recheck"].__setitem__("is_real_model_output", True), "mechanical synthetic recheck"),
            ("expert review invented", lambda d: d["oneshot-qa-trace-audit.json"]["counts"].__setitem__("expert_reviewed_items", 1), "QA audit"),
            ("safety expert approved", lambda d: d["oneshot-safety-contract.json"]["rows"][0].__setitem__("expert_signed", True), "safety boundary"),
            ("external message sent", lambda d: d["oneshot-owner-action-pack.json"]["gates"][0].__setitem__("legacy_template_sent", True), "owner action pack"),
            ("one-shot marked complete", lambda d: d["oneshot-local-work-ledger.json"]["overall"].__setitem__("v05_or_v06_complete", True), "local ledger"),
            ("predecessor changed", lambda d: d["predecessor-recheck.json"].__setitem__("ok", False), "predecessor"),
        ]
        for label, tamper, expected in cases:
            with self.subTest(label=label):
                changed = copy.deepcopy(self.data)
                tamper(changed)
                issues = chengfo.build_invariants(ROOT.parent, changed, {"ok": True})
                self.assertTrue(any(expected in issue for issue in issues), f"{expected!r} not in {issues!r}")


if __name__ == "__main__":
    unittest.main()
