#!/usr/bin/env python3
"""Offline tests: supplied-record facts, fail-closed gates, archive hygiene."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import chengfo  # noqa: E402
import common  # noqa: E402
import gates  # noqa: E402
import handoffs  # noqa: E402
import integrated  # noqa: E402
import metadata  # noqa: E402


class CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ws = Path(os.environ.get("CHENGFO_WORKSPACE", "/Users/ray/Documents")).expanduser().resolve()
        if not cls.ws.is_dir():
            raise unittest.SkipTest(f"workspace fixture not supplied: {cls.ws}")
        cls.ledger = metadata.build_version_ledger(cls.ws)
        cls.obs = metadata.build_observation_metrics(cls.ws)
        cls.gaps = handoffs.build_all_handoffs(cls.ws)
        cls.matrix = gates.build_acceptance_matrix(cls.ws)
        cls.decision = gates.build_release_decision(cls.ws)
        cls.integrated = integrated.build_integrated(cls.ws, {
            "observation-metrics.json": cls.obs,
            "external-actions.json": cls.gaps["external-actions.json"],
            "version-ledger.json": cls.ledger,
        })

    def test_integrated_truth_table_is_unique_and_fail_closed(self):
        truth = self.integrated["project-truth-table.json"]
        c = truth["counts"]
        self.assertEqual(c["work_packages_preserved"], 22)
        self.assertEqual(c["modules_total"], 12)
        self.assertEqual(c["limited_internal_draft_modules"], 5)
        self.assertEqual(c["blocked_source_modules"], 7)
        self.assertEqual(c["modules_accepted_complete"], 0)
        self.assertEqual(c["draft_course_units"], 6)
        self.assertEqual(c["author_listed_course_objectives"], 25)
        self.assertEqual(c["gaps_open"], 11)
        self.assertEqual(c["acceptance_items"], 14)
        self.assertEqual(c["acceptance_items_accepted"], 0)
        self.assertEqual(c["external_gates_satisfied"], 0)
        for key in ("real_expert_signatures", "rights_cleared_sources", "real_model_runs",
                    "real_human_semantic_ratings", "real_user_trial_activities"):
            self.assertEqual(c[key], 0, key)
        overall = truth["overall"]
        self.assertEqual(overall["release_decision"], "blocked")
        for key, value in overall.items():
            if key != "release_decision":
                self.assertIs(value, False, key)
        self.assertEqual(len(truth["corrections_log"]), 3)
        self.assertTrue(all(m["acceptance_status"] == "not_accepted" for m in truth["modules"]))

    def test_integrated_module_sheet_preserves_scope_and_mapping_limits(self):
        matrix = integrated.build_module_matrix(self.ws, {
            "observation-metrics.json": self.obs,
            "external-actions.json": self.gaps["external-actions.json"],
            "version-ledger.json": self.ledger,
        })
        rows = {m["module_id"]: m for m in matrix["modules"]}
        self.assertEqual(len(rows), 12)
        self.assertEqual(matrix["counts"], {"modules": 12, "with_internal_course_drafts": 5,
                                            "blocked_source": 7, "accepted_complete": 0})
        for mid in ("T1-L1", "T2-L1", "T3-L1", "T4-L1", "T4-L2"):
            self.assertIsNotNone(rows[mid]["course_or_design"])
            self.assertEqual(len(rows[mid]["course_or_design"]["course"]["sha256"]), 64)
        self.assertEqual(sum(len(m["draft_unit_ids"]) for m in rows.values()), 6)
        self.assertEqual(sum(m["author_drafted_objective_count"] for m in rows.values()), 25)
        for mid, row in rows.items():
            if mid not in ("T1-L1", "T2-L1", "T3-L1", "T4-L1", "T4-L2"):
                self.assertIsNone(row["course_or_design"])
                self.assertEqual(row["deliverable_state"], "blocked_source_no_course_draft")
                self.assertTrue(row["course_or_design"] is None)
                ctx = row["source_registry_context"]
                self.assertTrue(ctx["request_ids"])
                self.assertTrue(ctx["open_requests"])
                self.assertIn("M4-4 登记的未关闭来源请求", row["blocked_source_reason"])
                for req in ctx["open_requests"]:
                    self.assertTrue(req["open"])
                    self.assertIn(req["required_edition_or_locator"], row["blocked_source_reason"])
                    self.assertEqual(req["candidate_is_authorized_for_content"], False)
        for mid in ("T4-L1", "T4-L2"):
            unit = rows[mid]["course_or_design"]["course"]["units"][0]
            for o in unit["objectives"]:
                self.assertEqual(o["evidence_ids"], [])
                self.assertEqual(o["source_mapping_status"],
                                 "outcome_level_evidence_mapping_not_defined_in_source")

    def test_task_traceability_separates_local_delivery_from_real_gates(self):
        trace = self.integrated["task-traceability.json"]
        self.assertEqual(trace["status"], "author_side_requirement_trace_not_acceptance")
        self.assertEqual(trace["counts"]["requirements_traced"], len(trace["rows"]))
        self.assertEqual(trace["counts"]["requirements_traced"], 22)
        self.assertEqual(trace["counts"]["by_status"], {
            "external_input_not_received": 4,
            "local_artifact_complete": 7,
            "not_authorized_not_started": 3,
            "partially_prepared_external_pending": 8,
        })
        self.assertEqual(trace["counts"]["real_external_gates_satisfied"], 0)
        self.assertEqual(trace["counts"]["release_decision"], "blocked")
        self.assertFalse(trace["counts"]["v05_complete"])
        self.assertEqual(len({r["id"] for r in trace["rows"]}), len(trace["rows"]))
        known_gates = {g["gate_id"] for g in self.integrated["external-evidence-registry.json"]["gates"]}
        for row in trace["rows"]:
            self.assertTrue(row["evidence"])
            self.assertTrue(row["remaining"])
            self.assertTrue(row["candidate_artifacts"], row["id"])
            for rel in row["candidate_artifacts"]:
                self.assertTrue((ROOT / rel).is_file(), rel)
            for rel in row["source_inputs"]:
                self.assertTrue((self.ws / rel).is_file(), rel)
            self.assertTrue(set(row["external_gates"]) <= known_gates, row["id"])
        by_id = {r["id"]: r for r in trace["rows"]}
        self.assertIn("36 题", by_id["T2-04"]["evidence"])
        self.assertIn("9 个合成机械探针", by_id["T2-04"]["evidence"])
        self.assertIn("真实模型运行均 0", by_id["T2-04"]["evidence"])
        self.assertEqual(by_id["T3-04"]["status"], "not_authorized_not_started")
        self.assertEqual(by_id["T3-05"]["status"], "not_authorized_not_started")
        self.assertEqual(by_id["T4-03"]["status"], "not_authorized_not_started")

    def test_rights_dockets_offer_no_clearance_or_fake_authorization(self):
        d = self.integrated["rights-clearance-dockets.json"]
        self.assertEqual(d["counts"], {"sources_observed": 20, "cleared": 0})
        self.assertEqual(len({s["source_id"] for s in d["sources"]}), 20)
        for s in d["sources"]:
            self.assertFalse(s["project_cleared"], s["source_id"])
            self.assertFalse(s["recorded_authorization_received"], s["source_id"])
            self.assertFalse(s["may_use_template_as_clearance"], s["source_id"])
            self.assertEqual(len(s["required_confirmation"]), 3)
            self.assertTrue(s["origins"])

    def test_external_register_requires_original_evidence_and_roles(self):
        ext = self.integrated["external-evidence-registry.json"]
        self.assertEqual(ext["counts"], {"gates": 11, "satisfied": 0, "not_received": 11,
                                         "verified_evidence_records": 0})
        self.assertEqual(len(ext["gates"]), 11)
        for g in ext["gates"]:
            self.assertTrue(g["external_owner_role"])
            self.assertTrue(g["gap_ids"])
            self.assertEqual(g["status"], "not_received")
            self.assertFalse(g["template_is_evidence"])
            self.assertGreaterEqual(len(g["artifact_requirements"]), 3)
            self.assertIn("sha256", g["receipt_fields"])
        decisions = self.integrated["user-decision-pack.json"]
        self.assertEqual(decisions["counts"], {"decisions": 6, "approved": 0, "external_sends": 0,
                                               "payments": 0, "recruitments": 0})
        for d in decisions["decisions"]:
            self.assertFalse(d["approval_received"])
            self.assertIn("未承诺", d["budget"])
            self.assertTrue(d["ready_author_materials"])
            for rel in d["ready_author_materials"]:
                if rel.startswith("data/"):
                    self.assertTrue((ROOT / rel).is_file(), rel)

    def test_ledger_has_22_measured_archives(self):
        rows = self.ledger["rows"]
        self.assertEqual(len(rows), 22)
        self.assertEqual(self.ledger["package_count"], 22)
        self.assertEqual(len({r["work_package"] for r in rows}), 22)
        for r in rows:
            self.assertTrue(r["zip"]["zip_crc_ok"], r["work_package"])
            self.assertEqual(r["zip"]["zip_duplicate_names"], 0)
            self.assertGreater(r["source_tree"]["file_count"], 0)
            self.assertEqual(len(r["source_tree"]["tree_sha256"]), 64)

    def test_m4_13_is_preserved_not_formally_frozen(self):
        row = next(r for r in self.ledger["rows"] if r["work_package"] == "M4-13")
        self.assertEqual(row["zip"]["zip_bytes"], 77603)
        self.assertEqual(row["zip"]["zip_member_count"], 32)
        self.assertEqual(row["zip"]["zip_sha256"], "4abc6f3f09a20020a6f32585886b2dbc9c45c2191b31bf46b6514c9b01d3cff5")
        self.assertEqual(self.ledger["review_status"], "prior_batch_candidate_review_passed_user_reported_not_new_candidate_acceptance")
        self.assertEqual(row["current_disposition"], "technical_review_and_rerun_reported_passed_not_formally_frozen")
        self.assertEqual(self.ledger["counts"]["not_formally_frozen_user_decision_pending"], 1)
        self.assertFalse(row["new_freeze_or_acceptance_granted_by_this_candidate"])
        self.assertNotEqual(row["current_disposition"], "formally_frozen")

    def test_dependency_graph_and_readonly_baseline(self):
        graph = metadata.build_dependency_graph(self.ledger)
        self.assertEqual(len(graph["nodes"]), 22)
        self.assertEqual(len(graph["edges"]), 53)
        self.assertTrue(graph["no_missing_reference"])
        self.assertTrue(graph["acyclic"])
        self.assertEqual(list(graph["transitive_predecessors"]), graph["nodes"])
        self.assertEqual(len(graph["transitive_predecessors"]["M4-13"]), 21)
        baseline = metadata.build_readonly_baseline(self.ws, self.ledger)
        self.assertEqual(baseline["row_count"], 77)
        check = metadata.verify_baseline(self.ws, baseline)
        self.assertTrue(check["ok"], check["changes"])
        self.assertEqual(check["changes"], [])

    def test_coverage_is_five_drafts_seven_blocked_zero_accepted(self):
        counts = self.obs["counts"]
        self.assertEqual(counts["modules_total"], 12)
        self.assertEqual(counts["limited_internal_draft_modules"], 5)
        self.assertEqual(counts["blocked_source_modules"], 7)
        self.assertEqual(counts["modules_accepted_complete"], 0)
        self.assertEqual(counts["draft_course_units"], 6)
        self.assertEqual(counts["author_listed_objectives_not_normalized"], 25)
        self.assertFalse(counts["v05_complete"])
        self.assertTrue(counts["release_blocked"])
        cov = metadata.build_coverage_matrix(self.ws)
        self.assertEqual(len(cov["rows"]), 12)
        self.assertTrue(all(r["acceptance_status"] == "not_accepted" for r in cov["rows"]))
        self.assertTrue(all(r["evidence_bound_objective_count"] is None for r in cov["rows"]))

    def test_model_slots_all_not_run_no_real_ratings(self):
        c = self.obs["counts"]
        m = self.obs["model_evaluation"]
        self.assertEqual(c["model_slots"], 36)
        self.assertEqual(c["model_slots_not_run"], 36)
        self.assertEqual(c["completed_model_runs_in_records"], 0)
        self.assertEqual(c["real_model_runs_declared"], 0)
        self.assertEqual(c["paid_model_calls_declared"], 0)
        self.assertEqual(c["real_human_semantic_ratings_declared"], 0)
        self.assertEqual(m["responses_present"], 0)
        self.assertEqual(m["raw_responses_present"], 0)
        self.assertEqual(m["records_with_cost"], 0)
        self.assertTrue(m["all_records_prompt_absent"])
        self.assertTrue(m["all_records_authorization_not_requested"])
        self.assertTrue(m["all_records_allow_paid_false"])

    def test_real_trial_all_zero_and_synthetic_not_counted(self):
        c = self.obs["counts"]
        a = self.obs["real_activity"]
        s = self.obs["fictional_or_simulated"]
        self.assertEqual(c["real_user_trial_activity_total"], 0)
        self.assertEqual(c["real_user_trial_categories_nonzero"], 0)
        self.assertEqual(len(a["trial_actual_counts"]), 10)
        self.assertTrue(all(v == 0 for v in a["trial_actual_counts"].values()))
        self.assertTrue(s["m4_6_is_fictional"])
        self.assertEqual(s["fictional_submissions"], 2)
        self.assertEqual(s["fictional_assessments"], 2)
        self.assertTrue(s["m4_12_simulation_all_expectations_met"])
        self.assertTrue(s["m4_12_simulation_is_synthetic_only"])
        self.assertEqual(c["real_learning_evidence_records_m4_6"], 0)

    def test_experts_rights_authorizations_zero(self):
        c = self.obs["counts"]
        r = self.obs["rights"]
        self.assertEqual(r["registered_sources"], 7)
        self.assertEqual(r["expansion_use_allowed_true_count"], 0)
        self.assertEqual(r["open_registered_requests"], 8)
        self.assertEqual(c["real_expert_signatures_recorded_conservative"], 0)
        self.assertEqual(c["real_authorization_records_m4_10"], 0)
        self.assertEqual(c["rights_cleared_sources_m4_10"], 0)
        evidence = metadata.build_evidence_index(self.ws)
        entries = {e["evidence_key"]: e for e in evidence["entries"]}
        self.assertEqual(len(entries), 23)
        self.assertEqual(entries["TASK-INTEGRATION"]["path"], "chengfo-v05-project-completion-task.md")
        self.assertEqual(entries["TASK-INTEGRATION"]["status"], "task_instruction")
        self.assertEqual(len(entries["TASK-INTEGRATION"]["sha256"]), 64)
        for row in evidence["entries"]:
            self.assertTrue((self.ws / row["path"]).is_file())
            self.assertEqual(row["bytes"], (self.ws / row["path"]).stat().st_size)

    def test_handoffs_are_unexecuted_and_dossier_unsent(self):
        gap = self.gaps["gap-register.json"]
        action = self.gaps["external-actions.json"]
        mail = self.gaps["outbound-email-templates.json"]
        forms = self.gaps["form-checklist.json"]
        review = self.gaps["expert-review-dossiers.json"]
        self.assertEqual(len(gap["gaps"]), 11)
        self.assertEqual(gap["counts"]["open"], 11)
        self.assertEqual(gap["counts"]["closed"], 0)
        self.assertEqual(len(action["actions"]), 11)
        self.assertEqual(action["counts"]["sent"], 0)
        self.assertEqual(action["counts"]["contacted"], 0)
        self.assertEqual(len(mail["templates"]), 11)
        self.assertEqual(mail["counts"]["sent"], 0)
        self.assertEqual(len(forms["forms"]), 24)
        self.assertEqual(forms["counts"]["real_completed_entries_total"], 0)
        self.assertTrue(all(f["real_completed_entries"] == 0 for f in forms["forms"]))
        self.assertTrue(all(not f["usable_as_real_human_or_authorization_evidence"] for f in forms["forms"]))
        self.assertEqual(review["counts"]["dossiers"], 4)
        self.assertEqual(review["counts"]["questions"], 43)
        self.assertEqual(sum(len(d["questions"]) for d in review["dossiers"]), 43)
        self.assertEqual(review["counts"]["assigned_real_experts"], 0)
        self.assertEqual(review["counts"]["recorded_real_signatures"], 0)
        self.assertEqual(review["counts"]["externally_sent"], 0)

    def test_acceptance_has_seven_views_and_no_passes(self):
        self.assertEqual(self.matrix["gate_keys"], gates.GATE_KEYS)
        self.assertEqual(len(self.matrix["gate_keys"]), 7)
        self.assertEqual(self.matrix["counts"]["items"], 14)
        self.assertEqual(len(self.matrix["rows"]), 14)
        self.assertEqual(self.matrix["counts"]["accepted"], 0)
        self.assertFalse(self.matrix["acceptance_granted"])
        for row in self.matrix["rows"]:
            self.assertEqual(row["overall"], "not_accepted")
            self.assertFalse(row["can_this_candidate_grant_acceptance"])
            self.assertEqual(set(row["gate_statuses"]), set(gates.GATE_KEYS))
            self.assertNotIn("met_author_side_offline", [v for k, v in row["gate_statuses"].items() if k != "author_offline"])

    def test_release_decision_is_fail_closed_blocked(self):
        d = self.decision
        self.assertEqual(d["decision"], "blocked")
        self.assertEqual(len(d["blocking_reasons"]), 10)
        self.assertTrue(all(r["satisfied"] is False for r in d["blocking_reasons"]))
        for field in ("release_authorized", "v05_complete", "accepted", "formal_freeze_granted",
                      "publication_allowed", "charging_allowed", "m4_14_started", "m4_14_authorized",
                      "external_contact_authorized", "paid_model_call_authorized",
                      "real_user_recruitment_or_data_collection_authorized", "all_blocking_reasons_resolved"):
            self.assertIs(d[field], False, field)
        self.assertFalse(d["changed_original_M4_13_status"])
        self.assertIn("technical review passed", d["m4_13_review_state"])
        self.assertIn("not formally frozen", d["m4_13_review_state"])

    def test_generated_data_matches_recomputation_when_built(self):
        key_map = {
            "version-ledger.json": lambda: self.ledger,
            "observation-metrics.json": lambda: self.obs,
            "acceptance-matrix.json": lambda: self.matrix,
            "release-decision.json": lambda: self.decision,
            "gap-register.json": lambda: self.gaps["gap-register.json"],
        }
        for rel, fn in key_map.items():
            path = ROOT / "data" / rel
            if not path.is_file():
                return  # isolated source-only unit run; all/validate checks presence
            with self.subTest(rel=rel):
                self.assertEqual(common.read_json(path), fn())

    def test_static_manifest_and_tamper_detection(self):
        if (ROOT / "data/manifest.json").is_file():
            check = chengfo.verify_manifest(ROOT)
            self.assertTrue(check["ok"], check["issues"])
            manifest = common.read_json(ROOT / "data/manifest.json")
            self.assertNotIn("data/manifest.json", [e["path"] for e in manifest["files"]])
            self.assertTrue(all(not e["path"].startswith("results/") for e in manifest["files"]))
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "mini"
            root.mkdir()
            for rel, text in {"README.md": "a\n", "CHANGELOG.md": "b\n",
                              "PUBLIC-BETA-RELEASE.md": "发布说明\n",
                              "chengfo.py": "# entry\n"}.items():
                (root / rel).write_text(text, encoding="utf-8")
            first = chengfo.build_manifest(root)
            self.assertEqual(first["issues"], [])
            chengfo.write_manifest(root)
            self.assertTrue(chengfo.verify_manifest(root)["ok"])
            (root / "README.md").write_text("changed\n", encoding="utf-8")
            bad = chengfo.verify_manifest(root)
            self.assertFalse(bad["ok"])
            self.assertTrue(any("sha256 mismatch" in s for s in bad["issues"]))
            (root / "docs").mkdir()
            (root / "docs/new.md").write_text("unlisted\n", encoding="utf-8")
            self.assertFalse(chengfo.verify_manifest(root)["ok"])

    def test_archive_roundtrip_deterministic_and_refuses_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            temp = Path(td)
            root = temp / "pkg"
            root.mkdir()
            (root / "README.md").write_text("说明\n", encoding="utf-8")
            (root / "CHANGELOG.md").write_text("变更\n", encoding="utf-8")
            (root / "PUBLIC-BETA-RELEASE.md").write_text("发布说明\n", encoding="utf-8")
            (root / "chengfo.py").write_text("print('entry')\n", encoding="utf-8")
            chengfo.write_manifest(root)
            (root / "results").mkdir()
            (root / "results/self-test-report.json").write_text('{"ok": true}\n', encoding="utf-8")
            out = temp / "pkg.zip"
            r1 = chengfo.write_archive(root, out)
            first = out.read_bytes()
            first_members = list(zipfile.ZipFile(out).namelist())
            # The generated external report is excluded from the next archive.
            r2 = chengfo.write_archive(root, out)
            self.assertEqual(out.read_bytes(), first)
            self.assertEqual(r1["zip_sha256"], r2["zip_sha256"])
            self.assertEqual(set(first_members), {"README.md", "CHANGELOG.md", "PUBLIC-BETA-RELEASE.md",
                                                  "chengfo.py", "data/manifest.json",
                                                  "results/self-test-report.json"})
            self.assertTrue(r1["zip_crc_ok"])
            self.assertEqual(r1["zip_duplicate_names"], 0)
            with zipfile.ZipFile(out) as zf:
                self.assertIsNone(zf.testzip())
                self.assertEqual(zf.read("chengfo.py").decode("utf-8"), "print('entry')\n")
            (root / "chengfo.py").write_text("tampered\n", encoding="utf-8")
            with self.assertRaises(chengfo.CandidateError):
                chengfo.write_archive(root, out)

    def test_archive_member_traversal_rejected(self):
        self.assertEqual(chengfo.validate_archive_names(["chengfo.py", "data/manifest.json"]), [])
        for bad in ("../escape", "/absolute", "a/../../b", "win\\path", "x//", ""):
            with self.subTest(bad=bad):
                self.assertTrue(chengfo.validate_archive_names(["ok.txt", bad]))
        self.assertTrue(chengfo.validate_archive_names(["same", "same"]))

    def test_cli_shared_workspace_before_and_after_subcommand(self):
        for argv in (["--workspace", str(self.ws), "validate"], ["validate", "--workspace", str(self.ws)]):
            with self.subTest(argv=argv):
                parsed = chengfo.parser().parse_args(argv)
                self.assertEqual(parsed.command, "validate")
                self.assertEqual(Path(parsed.workspace).resolve(), self.ws)
        parsed = chengfo.parser().parse_args(["manifest", "--workspace", str(self.ws)])
        self.assertEqual(parsed.command, "manifest")
        for argv in (["--workspace", str(self.ws), "truth"], ["truth", "--workspace", str(self.ws)]):
            parsed = chengfo.parser().parse_args(argv)
            self.assertEqual(parsed.command, "truth")
            self.assertEqual(Path(parsed.workspace).resolve(), self.ws)


if __name__ == "__main__":
    unittest.main()
