#!/usr/bin/env python3
"""One entry point for the integrated V0.5 completion candidate.

Every subcommand accepts the same --workspace, either before or after the
subcommand. The candidate only writes inside its own root (or /tmp for an
independent clean-extraction self-check); real-world actions are never taken.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))

import common  # noqa: E402
import gates  # noqa: E402
import handoffs  # noqa: E402
import integrated  # noqa: E402
import local_completion  # noqa: E402
import metadata  # noqa: E402
import oneshot  # noqa: E402
import oneshot_audit  # noqa: E402
import v05  # noqa: E402
from metadata import DATE  # noqa: E402


ARCHIVE_TIME = (2026, 12, 25, 0, 0, 0)
MANIFEST_REL = "data/manifest.json"
REPORT_RESULT_FILES = (
    "results/baseline-recheck.json",
    "results/self-test-report.json",
    "results/validation-report.json",
    "results/closeout-report.md",
)
ARCHIVE_REPORT = "results/archive-build-report.json"
EXTRACTION_REPORT = "results/independent-extraction-verification.json"


class CandidateError(RuntimeError):
    pass


def dumps(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def _load_data_file(root, rel, default=None):
    path = Path(root) / rel
    if not path.is_file():
        return default
    return common.read_json(path)


def build_package_summary(data):
    # The v0.4 observation snapshot is kept verbatim for history; current
    # module/course counts come from the authoritative V0.5 truth table.
    obs = data["observation-metrics.json"]["counts"]
    beta = data["public-beta-readiness.json"]
    local = data["local-completion-summary.json"]
    v05 = data["v05-project-truth-table.json"]["counts"]
    unified = data["oneshot-source-rights-unified.json"]["counts"]
    owner = data["oneshot-owner-action-pack.json"]["counts"]
    counts = dict(obs)
    counts.update({
        "authoritative_module_course_source": "data/v05-project-truth-table.json",
        "work_packages_total": v05["work_packages_preserved"],
        "modules_total": v05["modules_total"],
        "limited_internal_draft_modules": v05["limited_internal_draft_modules"],
        "blocked_source_modules": v05["blocked_source_modules"],
        "modules_accepted_complete": v05["modules_accepted_complete"],
        "draft_course_units": v05["draft_course_units"],
        "author_listed_course_objectives": v05["author_listed_course_objectives"],
        "author_listed_objectives_not_normalized": v05["author_listed_course_objectives"],
        "new_authored_exercises": local["new_authored_exercises_total"],
        "expert_decision_questions": local["expert_decision_questions_total"],
        "model_activity_source": "data/observation-metrics.json (all model/real-activity fields remain 0 or not_run)",
    })
    return {
        "schema_version": "chengfo-v05-package-summary-v0.5",
        "generated_date": DATE,
        "status": "author_side_public_beta_candidate_ready_for_owner_upload",
        "recorded_scope": "offline_build_snapshot",
        "status_interpretation": "Offline build-time judgment only. Actual release history and live repository/tag status are recorded in README.md, CHANGELOG.md and PUBLIC-BETA-RELEASE.md; this JSON does not claim to observe GitHub.",
        "counts": counts,
        "count_sources": {
            "modules_course_units_and_objectives": "data/v05-project-truth-table.json",
            "author_supplements_exercises_and_feedback_questions": "data/local-completion-summary.json",
            "model_and_real_activity_zero_fields": "data/observation-metrics.json (historical snapshot; unchanged zeros)",
            "rights_and_sources": "data/oneshot-source-rights-unified.json",
            "external_gates": "data/oneshot-owner-action-pack.json",
            "legacy_m4_records": "data/external-actions.json, data/outbound-email-templates.json, data/form-checklist.json, data/expert-review-dossiers.json",
        },
        "handoff_counts": {
            "open_gaps": data["gap-register.json"]["counts"]["total"],
            "external_gates_not_received": data["external-evidence-registry.json"]["counts"]["not_received"],
            "external_action_items_not_sent": owner["external_gates"],
            "author_feedback_questions": local["expert_decision_questions_total"],
            "author_activity_exercises": local["new_authored_exercises_total"],
            "acceptance_items": data["acceptance-matrix.json"]["counts"]["items"],
            "acceptance_accepted": data["acceptance-matrix.json"]["counts"]["accepted"],
            "release_blocking_reasons": data["release-decision.json"]["blocking_reason_count"],
            "rights_sources_observed_unified": unified["sources_total"],
            "rights_sources_legacy_m4_10": unified["legacy_m4_10_sources"],
            "rights_sources_cleared": unified["project_cleared"],
            "user_decisions_awaiting": data["user-decision-pack.json"]["counts"]["decisions"],
            "legacy_m4_external_actions_not_sent": data["external-actions.json"]["counts"]["total"],
            "legacy_m4_email_templates_not_sent": data["outbound-email-templates.json"]["counts"]["templates"],
            "legacy_m4_forms_observed": data["form-checklist.json"]["counts"]["listed"],
            "legacy_m4_expert_review_questions": data["expert-review-dossiers.json"]["counts"]["questions"],
            "legacy_m4_rights_sources_observed": data["rights-clearance-dockets.json"]["counts"]["sources_observed"],
            "namespace_note": data["oneshot-source-rights-unified.json"]["namespace_note"],
        },
        "release_decision": data["release-decision.json"]["decision"],
        "v05_complete": False,
        "release_authorized": False,
        "public_beta": {
            "status": beta["status"],
            "decision": beta["decision"],
            "recorded_scope": "offline_build_snapshot",
            "ready_for_owner_github_upload": beta["public_beta_ready"],
            "owner_authorization_observed": beta["owner_authorization_observed"],
            "author_supplements_structurally_valid": local["draft_teaching_supplements_structurally_valid"],
            "source_gap_briefs_structurally_valid": local["source_gap_briefs_structurally_valid"],
            "new_authored_exercises": local["new_authored_exercises_total"],
            "expert_decision_questions": local["expert_decision_questions_total"],
            "formal_expert_preapproval_is_not_a_beta_gate": True,
            "not_claimed": beta["not_claimed"],
        },
        "external_action_performed_by_build": False,
        "archive": {"file": integrated.ARCHIVE_NAME, "manifest_rel": MANIFEST_REL,
                    "timestamps_fixed": True, "archive_sha256_not_embedded": True},
        "scope": "Derived from supplied local records and the finished author-side materials. The owner has authorized a free public GitHub experimental beta for community feedback; actual release history is tracked in PUBLIC-BETA-RELEASE.md. This is not a formal V0.5 acceptance certificate and does not claim expert approval, rights clearance, or measured learning outcomes.",
    }


def build_all_data(workspace, root=None):
    ws = Path(workspace).resolve()
    root = Path(root or ROOT).resolve()
    ledger = metadata.build_version_ledger(ws)
    stored_baseline = _load_data_file(root, "data/readonly-baseline.json")
    if stored_baseline is None:
        baseline = metadata.build_readonly_baseline(ws, ledger)
    else:
        baseline = stored_baseline
        check = metadata.verify_baseline(ws, baseline)
        if not check["ok"]:
            raise CandidateError(f"read-only baseline mismatch; refusing to regenerate over changed evidence: {check['changes'][:4]}")
    data = {
        "version-ledger.json": ledger,
        "dependency-graph.json": metadata.build_dependency_graph(ledger),
        "coverage-matrix.json": metadata.build_coverage_matrix(ws),
        "evidence-index.json": metadata.build_evidence_index(ws),
        "observation-metrics.json": metadata.build_observation_metrics(ws),
        "acceptance-matrix.json": gates.build_acceptance_matrix(ws),
        "release-decision.json": gates.build_release_decision(ws),
        "author-side-readiness.json": gates.build_author_side_readiness(ws),
        "readonly-baseline.json": baseline,
    }
    for rel, value in handoffs.build_all_handoffs(ws).items():
        data[rel] = value
    data.update(integrated.build_integrated(ws, data))
    data["module-integration-matrix.json"] = integrated.build_module_matrix(ws, data)
    # V0.5 deepening is added alongside the earlier snapshot.  The earlier
    # five-draft truth and its fail-closed invariants are kept verbatim for a
    # reproducible before/after record; the v0.5 truth is the current view.
    data.update(v05.build_v05(ws, root, data))
    # One-shot local closeout: audit the unchanged predecessor, consolidate
    # materials and recompute local checks.  It never upgrades a real-world gate.
    data.update(oneshot_audit.build_oneshot(ws, root, data))
    # Author-side V0.5 teaching supplements and source-gap briefs are a new,
    # separate layer. They add local material but never accepted modules or
    # real-world evidence.
    data.update(local_completion.build_local_completion(ws, root, data))
    # Compare/write one canonical JSON value model: in-memory tuples and their
    # serialized list equivalents must not look like stale generated data.
    data = json.loads(json.dumps(data, ensure_ascii=False))
    data["package-summary.json"] = build_package_summary(data)
    return data


def write_data_files(workspace, root=None):
    root = Path(root or ROOT).resolve()
    data = build_all_data(workspace, root)
    for rel in sorted(data):
        common.write_json(root / "data" / rel, data[rel])
    for rel, text in integrated.markdown_for_integrated(data).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for rel, text in v05.markdown_for_v05(data).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for rel, text in oneshot.markdown_for_oneshot(data).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for rel, text in local_completion.markdown_for_local(data).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return data


def build_manifest(root=None):
    root = Path(root or ROOT).resolve()
    entries, issues = [], []
    for rel in common.static_files(root):
        if rel == MANIFEST_REL:
            issues.append(f"manifest cannot include itself: {rel}")
            continue
        p = root / rel
        if p.is_symlink() or not p.is_file():
            issues.append(f"missing, nonregular or symlink: {rel}")
            continue
        entries.append({"path": rel, "bytes": p.stat().st_size, "sha256": common.sha256_file(p)})
    paths = [e["path"] for e in entries]
    if len(paths) != len(set(paths)):
        issues.append("duplicate paths in manifest")
    entries_text = "".join(f"{e['path']}\t{e['bytes']}\t{e['sha256']}\n" for e in entries)
    return {
        "schema_version": "chengfo-v05-closeout-no-self-hash-manifest-v0.1",
        "generated_date": DATE,
        "status": "ready_for_archive_if_validation_also_passes" if not issues else "invalid",
        "algorithm": "sha256",
        "scope": "Static candidate files only: CHANGELOG.md, README.md, chengfo.py, data/**, docs/**, scripts/**, tests/**. Excludes data/manifest.json (cannot hash itself), results/** (runtime reports), caches and archives.",
        "excluded": ["data/manifest.json", "results/**", "**/__pycache__/**", "*.pyc", ".DS_Store", "archive and extracted copies"],
        "file_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "entries_sha256": common.sha256_bytes(entries_text.encode("utf-8")),
        "files": entries,
        "issues": issues,
    }


def write_manifest(root=None):
    root = Path(root or ROOT).resolve()
    manifest = build_manifest(root)
    if manifest["issues"]:
        raise CandidateError(f"manifest inputs invalid: {manifest['issues']}")
    common.write_json(root / MANIFEST_REL, manifest)
    return manifest


def verify_manifest(root=None):
    root = Path(root or ROOT).resolve()
    path = root / MANIFEST_REL
    issues = []
    if not path.is_file():
        return {"ok": False, "issues": ["data/manifest.json missing"], "checked_files": 0}
    manifest = common.read_json(path)
    rows = manifest.get("files", [])
    paths = [r.get("path") for r in rows]
    expected_paths = [p for p in common.static_files(root) if p != MANIFEST_REL]
    if len(paths) != len(set(paths)):
        issues.append("duplicate manifest paths")
    if sorted(paths) != sorted(expected_paths):
        issues.append("manifest path set differs from current static file set")
    for r in rows:
        rel = r.get("path", "")
        p = root / rel
        if rel == MANIFEST_REL or rel.startswith("results/") or ".." in Path(rel).parts or Path(rel).is_absolute():
            issues.append(f"forbidden manifest path: {rel}")
            continue
        if p.is_symlink() or not p.is_file():
            issues.append(f"listed file missing or symlink: {rel}")
            continue
        if p.stat().st_size != r.get("bytes"):
            issues.append(f"byte size mismatch: {rel}")
        if common.sha256_file(p) != r.get("sha256"):
            issues.append(f"sha256 mismatch: {rel}")
    entries_text = "".join(f"{r['path']}\t{r['bytes']}\t{r['sha256']}\n" for r in rows)
    if common.sha256_bytes(entries_text.encode("utf-8")) != manifest.get("entries_sha256"):
        issues.append("entries_sha256 mismatch")
    if manifest.get("file_count") != len(rows) or manifest.get("total_bytes") != sum(r.get("bytes", 0) for r in rows):
        issues.append("manifest aggregate count/bytes mismatch")
    return {"ok": not issues, "issues": issues, "checked_files": len(rows),
            "entries_sha256": manifest.get("entries_sha256"),
            "manifest_sha256": common.sha256_file(path)}


def build_invariants(workspace, data, baseline_check):
    ws = Path(workspace).resolve()
    issues = []
    ledger = data["version-ledger.json"]
    deps = data["dependency-graph.json"]
    obs = data["observation-metrics.json"]
    decision = data["release-decision.json"]
    matrix = data["acceptance-matrix.json"]
    c = obs["counts"]
    if len(ledger["rows"]) != 22 or ledger["package_count"] != 22:
        issues.append("expected 22 measured work packages")
    if any(not r["zip"]["zip_crc_ok"] or r["zip"]["zip_duplicate_names"] != 0 for r in ledger["rows"]):
        issues.append("one or more upstream archives failed CRC or duplicate-name check")
    if deps["missing_references"] or not deps["acyclic"]:
        issues.append("dependency graph has missing references or cycle")
    if c["modules_total"] != 12 or c["modules_accepted_complete"] != 0:
        issues.append("coverage counts do not support an incomplete course with zero acceptance")
    if c["model_slots"] != 36 or c["completed_model_runs_in_records"] != 0 or c["paid_model_calls_declared"] != 0:
        issues.append("model ledger is not the expected all-not-run zero-activity state")
    if c["real_human_semantic_ratings_declared"] != 0 or c["real_model_runs_declared"] != 0:
        issues.append("declared real model/rating activity is not zero")
    if c["real_user_trial_activity_total"] != 0 or c["real_user_trial_categories_nonzero"] != 0:
        issues.append("real trial activity is not the expected all-zero state")
    if c["real_expert_signatures_recorded_conservative"] != 0 or c["real_authorization_records_m4_10"] != 0:
        issues.append("expert signature/authorization is not the expected zero state")
    if matrix["counts"]["items"] != 14 or matrix["counts"]["accepted"] != 0 or matrix["acceptance_granted"]:
        issues.append("acceptance matrix would grant acceptance")
    if decision["decision"] != "blocked" or decision["release_authorized"] or decision["v05_complete"]:
        issues.append("release decision is not fail-closed blocked")
    for key in ("accepted", "formal_freeze_granted", "m4_14_authorized", "external_contact_authorized",
                "paid_model_call_authorized", "real_user_recruitment_or_data_collection_authorized"):
        if decision.get(key) is not False:
            issues.append(f"decision authorization flag must be false: {key}")
    if not all(r["satisfied"] is False for r in decision["blocking_reasons"]):
        issues.append("a recorded blocking reason was marked satisfied without supplied evidence")
    if not baseline_check["ok"]:
        issues.append("read-only baseline recheck failed")
    truth = data["project-truth-table.json"]
    tc = truth["counts"]
    if tc["modules_total"] != 12 or tc["limited_internal_draft_modules"] != 5 or tc["blocked_source_modules"] != 7 or tc["modules_accepted_complete"] != 0:
        issues.append("integrated truth table module counts violate measured state")
    if tc["external_gates_satisfied"] != 0 or data["external-evidence-registry.json"]["counts"]["not_received"] != 11:
        issues.append("external evidence registry claims received evidence without supplied originals")
    if data["rights-clearance-dockets.json"]["counts"]["cleared"] != 0:
        issues.append("rights docket claims clearance without an authorization")
    if any(r["project_cleared"] for r in data["rights-clearance-dockets.json"]["sources"]):
        issues.append("rights docket cleared flag set without evidence")
    if data["user-decision-pack.json"]["counts"]["approved"] != 0 or truth["overall"]["release_authorized"]:
        issues.append("user decision pack or truth table grants authorization")
    if "v05-project-truth-table.json" in data:
        v5 = data["v05-project-truth-table.json"]
        vc = v5["counts"]
        if (vc["limited_internal_draft_modules"] != 9 or vc["blocked_source_modules"] != 3
                or vc["modules_accepted_complete"] != 0 or vc["draft_course_units"] != 10
                or vc["author_listed_course_objectives"] != 37):
            issues.append("V0.5 truth table module/course counts violate measured local work")
        if any(vc[k] != 0 for k in ("real_expert_signatures", "rights_cleared_sources", "real_model_runs",
                                    "real_human_semantic_ratings", "real_user_trial_activities")):
            issues.append("V0.5 truth claims real-world activity without evidence")
        if (v5["overall"]["release_decision"] != "blocked" or v5["overall"]["v05_complete"]
                or v5["overall"]["release_authorized"]):
            issues.append("V0.5 truth must remain blocked, incomplete and unauthorized")
        if (data["witness-verification.json"]["errors"]
                or data["witness-verification.json"]["counts"]["hashes_ok"] != 11
                or data["witness-verification.json"]["counts"]["anchors_ok"] != 28):
            issues.append("V0.5 witness verification is not the expected verified-byte state")
        if (data["v05-course-pack.json"]["issues"]
                or data["v05-evidence-join.json"]["counts"]["verified_anchor_uses"] != 39):
            issues.append("V0.5 evidence join failed")
        if data["v05-gap-progress.json"]["counts"]["closed"] != 0 or data["v05-gap-progress.json"]["counts"]["open"] != 11:
            issues.append("V0.5 progress incorrectly closes gaps")
    # One-shot consolidation may prepare external materials and perform local
    # robustness audits, but it must never turn those into acceptance evidence.
    required_oneshot = {
        "predecessor-baseline.json", "predecessor-recheck.json",
        "oneshot-source-rights-unified.json", "oneshot-acceptance-remediation.json",
        "oneshot-module-tracker.json", "oneshot-course-path.json",
        "oneshot-qa-trace-audit.json", "oneshot-safety-contract.json",
        "oneshot-owner-action-pack.json", "oneshot-local-work-ledger.json",
    }
    if not required_oneshot.issubset(data):
        issues.append("one-shot derived records are incomplete")
    else:
        pre = data["predecessor-recheck.json"]
        if not pre.get("ok"):
            issues.append("unchanged predecessor 0.5 baseline recheck failed")
        rights = data["oneshot-source-rights-unified.json"]
        rc = rights["counts"]
        if (rc["sources_total"] != 26 or rc["legacy_m4_10_sources"] != 20 or rc["v05_new_witness_sources"] != 6
                or rc["project_cleared"] != 0 or rc["verified_authorization_records"] != 0
                or any(x["project_cleared"] or x["verified_authorization_record"] for x in rights["rows"])):
            issues.append("unified rights audit does not preserve observation-only zero-clearance state")
        acc = data["oneshot-acceptance-remediation.json"]
        if (acc["counts"] != {"items": 14, "overall_blocked": 14, "overall_pass": 0, "overall_not_applicable": 0,
                               "local_component_pass_technical_only": 2, "local_component_blocked": 12}
                or any(r["overall_status"] != "blocked" or r["accepted"] for r in acc["rows"])):
            issues.append("one-shot acceptance matrix grants or mislabels acceptance")
        tracker = data["oneshot-module-tracker.json"]
        if (tracker["counts"] != {"modules_total": 12, "limited_internal_draft": 9, "blocked_source": 3, "accepted": 0}
                or any(r["accepted"] or r["external_evidence_received"] for r in tracker["rows"])):
            issues.append("one-shot module tracker does not retain nine drafts and three blocked sources")
        path = data["oneshot-course-path.json"]
        if (path["counts"]["nodes"] != 12 or path["counts"]["available_units"] != 10
                or path["counts"]["unresolved_evidence_ids"] != 0
                or [(e["from"], e["to"]) for e in path["hard_text_edges_only"]] != [("T2-L2", "T2-L3")]):
            issues.append("one-shot course path invents units, unresolved references, or non-text hard edges")
        qa = data["oneshot-qa-trace-audit.json"]
        qc = qa["counts"]
        if (qc["total_items"] != 52 or qc["legacy_benchmark_items"] != 36 or qc["v05_course_assessment_items"] != 16
                or qc["old_unresolved_evidence_ids"] != 0 or qc["new_unresolved_evidence_ids"] != 0
                or qc["author_fabricated_controls_labeled"] != 6 or qc["safety_boundary_prompts"] != 6
                or qc["mechanical_synthetic_probes_passed"] != 9 or qc["mechanical_semantic_verdicts"] != 0
                or qc["expert_reviewed_items"] != 0 or qc["real_model_runs"] != 0 or qc["real_human_semantic_ratings"] != 0):
            issues.append("one-shot QA audit loses traceability, synthetic labels, or zero real-world counts")
        if qa["mechanical_probe_recheck"]["is_real_model_output"] or qa["mechanical_probe_recheck"]["real_model_runs"] != 0:
            issues.append("mechanical synthetic recheck presented as real model output")
        safety = data["oneshot-safety-contract.json"]
        if (safety["counts"] != {"domains": 6, "author_draft_rules": 6, "professionally_approved": 0, "real_service_records": 0}
                or safety["automated_classifier"] or safety["crisis_detection_accuracy_claimed"]
                or any(r["clinically_approved"] or r["expert_signed"] or r["real_case_tested"] for r in safety["rows"])):
            issues.append("safety boundary drafts overclaim professional or empirical validation")
        owner = data["oneshot-owner-action-pack.json"]
        if (owner["counts"]["external_gates"] != 11 or owner["counts"]["user_decisions_referenced"] != 6
                or owner["counts"]["received_or_sent"] != 0 or owner["counts"]["approved"] != 0
                or any(g["approval_received"] or g["budget_committed"] or g["legacy_template_sent"]
                       or g["verified_external_evidence_records"] != 0 or g["status"] != "not_received_not_sent"
                       for g in owner["gates"])):
            issues.append("owner action pack claims external sending, approval, clearance or evidence")
        ledger = data["oneshot-local-work-ledger.json"]
        if (ledger["overall"]["release_decision"] != "blocked" or ledger["overall"]["v05_or_v06_complete"]
                or ledger["overall"]["accepted_modules"] != 0 or ledger["overall"]["external_actions_taken"] != 0
                or ledger["overall"]["real_world_evidence_changed"]):
            issues.append("one-shot local ledger exceeds author-side limited-work boundary")
        local = data["local-completion-summary.json"]
        if (not local["all_author_side_files_structurally_valid"]
                or local["draft_teaching_supplements_structurally_valid"] != 9
                or local["source_gap_briefs_structurally_valid"] != 3
                or local["new_authored_exercises_total"] != 91
                or local["expert_decision_questions_total"] != 128
                or local["release_decision"] != "blocked"
                or local["release_authorized"] or local["v05_complete"]
                or local["modules_accepted_complete"] != 0
                or local["limited_internal_draft_modules"] != 9
                or local["blocked_source_modules"] != 3
                or local["real_expert_signatures_recorded"] != 0
                or local["real_model_runs"] != 0 or local["real_human_semantic_ratings"] != 0
                or local["real_learner_activity_total"] != 0 or local["rights_project_cleared"] != 0):
            issues.append("local completion layer is incomplete or overclaims acceptance/evidence")
        beta = data["public-beta-readiness.json"]
        if (not beta["public_beta_ready"] or not beta["owner_authorization_observed"]
                or beta["decision"] != "ready_for_owner_github_upload"
                or beta["formal_curriculum_release_decision_unchanged"] != "blocked"
                or beta["formal_release_blocks_this_experimental_beta"] is not False
                or beta["kept_truthful"]["modules_accepted_formally"] != 0
                or not beta["not_claimed"]):
            issues.append("public beta readiness missing, unauthorized, or overclaims formal acceptance")
    if issues:
        return issues
    # A structural check that recomputing the observation twice yields identical data.
    again = metadata.build_observation_metrics(ws)
    if again != obs:
        issues.append("observation metrics are nondeterministic")
    return issues


def validate_workspace(workspace, root=None, write_report=True):
    root = Path(root or ROOT).resolve()
    ws = Path(workspace).resolve()
    issues = []
    obs_counts = {}
    try:
        data = build_all_data(ws, root)
    except Exception as exc:
        issues.append(f"data recomputation failed: {type(exc).__name__}: {exc}")
        data = {}
    if data:
        for rel, expected in sorted(data.items()):
            stored = _load_data_file(root, "data/" + rel)
            if stored is None:
                issues.append(f"generated data missing: data/{rel}")
            elif stored != expected:
                issues.append(f"stored data stale or altered: data/{rel}")
        baseline = _load_data_file(root, "data/readonly-baseline.json")
        if baseline is None:
            issues.append("read-only baseline missing")
            baseline_check = {"ok": False, "changes": [{"issue": "missing baseline"}]}
        else:
            baseline_check = metadata.verify_baseline(ws, baseline)
        issues.extend(build_invariants(ws, data, baseline_check))
        manifest_check = verify_manifest(root)
        issues.extend(manifest_check["issues"])
        obs_counts = data["observation-metrics.json"]["counts"]
        v05_counts = data["v05-project-truth-table.json"]["counts"]
        local_counts = data["local-completion-summary.json"]
        counts = dict(obs_counts)
        counts.update({
            "authoritative_module_course_source": "data/v05-project-truth-table.json",
            "work_packages_total": v05_counts["work_packages_preserved"],
            "modules_total": v05_counts["modules_total"],
            "limited_internal_draft_modules": v05_counts["limited_internal_draft_modules"],
            "blocked_source_modules": v05_counts["blocked_source_modules"],
            "modules_accepted_complete": v05_counts["modules_accepted_complete"],
            "draft_course_units": v05_counts["draft_course_units"],
            "author_listed_course_objectives": v05_counts["author_listed_course_objectives"],
            "author_listed_objectives_not_normalized": v05_counts["author_listed_course_objectives"],
            "new_authored_exercises": local_counts["new_authored_exercises_total"],
            "expert_decision_questions": local_counts["expert_decision_questions_total"],
            "model_activity_source": "data/observation-metrics.json (all model/real-activity fields remain 0 or not_run)",
        })
        decision = data["release-decision.json"]
    else:
        baseline_check = {"ok": False}
        manifest_check = verify_manifest(root)
        counts = {}
        decision = {}
    report = {
        "schema_version": "chengfo-v05-closeout-validation-report-v0.1",
        "checked_date": DATE, "status": "valid" if not issues else "invalid",
        "ok": not issues, "workspace": "<author-workspace>",
        # Do not embed the invocation's absolute directory in the archived
        # report: a validated clean extraction should rebuild the same bytes
        # regardless of where it was unpacked.
        "candidate_root": ".",
        "checks": ["source evidence recomputation", "stored generated data equality",
                   "original read-only baseline", "fail-closed acceptance/release invariants",
                   "static manifest bytes and membership"],
        "counts": counts, "counts_recorded_scope": "current V0.5 module/course counts overlaid on the v0.4 observation snapshot zeros; see authoritative_module_course_source",
        "observation_counts_v04_snapshot": obs_counts if data else {},
        "baseline": baseline_check, "manifest": manifest_check,
        "public_beta_ready": bool(data and data.get("public-beta-readiness.json", {}).get("public_beta_ready")),
        "public_beta_decision": (data.get("public-beta-readiness.json", {}).get("decision")
                                 if data else None),
        "formal_release_decision": (data.get("release-decision.json", {}).get("decision")
                                    if data else None),
        "issues": issues,
        "limits": "Technical self-check by author-side code, not independent acceptance or real-world evaluation. The project owner authorizes a free public experimental beta for community testing; formal V0.5 curriculum certification remains blocked, and expert signatures, rights clearance, real model/human evaluations and learner outcomes are not claimed.",
    }
    if write_report:
        common.write_json(root / "results/validation-report.json", report)
    return report


def run_tests(workspace, root=None):
    root = Path(root or ROOT).resolve()
    ws = Path(workspace).resolve()
    env = os.environ.copy()
    env["CHENGFO_WORKSPACE"] = str(ws)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(root / "tests"),
                           "-p", "test_*.py", "-v"], cwd=root, env=env, text=True,
                          capture_output=True, timeout=120)
    cases = []
    for line in (proc.stderr + "\n" + proc.stdout).splitlines():
        m = re.match(r"^(test_[A-Za-z0-9_]+) \(([^)]+)\) \.\.\. (ok|FAIL|ERROR|skipped.*)$", line)
        if m:
            cases.append({"test": m.group(1), "module": m.group(2), "result": m.group(3)})
    ran = re.search(r"^Ran (\d+) tests? in", proc.stderr, re.M)
    failures = re.search(r"^FAILED \(([^)]+)\)", proc.stderr, re.M)
    report = {
        "schema_version": "chengfo-v05-closeout-self-test-report-v0.1",
        "checked_date": DATE, "ok": proc.returncode == 0,
        "status": "passed" if proc.returncode == 0 else "failed",
        "command": "python3 -m unittest discover -s tests -p test_*.py -v",
        "tests_run": int(ran.group(1)) if ran else len(cases),
        "cases": cases, "failures": failures.group(1) if failures else "",
        "exit_code": proc.returncode,
        "environment": {"python": f"{sys.version_info.major}.{sys.version_info.minor}",
                        "workspace_env": "CHENGFO_WORKSPACE"},
        "scope": "Offline unit tests using supplied records and small synthetic temp fixtures. They do not execute real-world trials, calls, reviews or rights actions.",
        "note": "Elapsed wall time is omitted so the archived report is deterministic; raw logs may differ in timing.",
    }
    if proc.returncode != 0:
        report["diagnostic_tail"] = "\n".join((proc.stdout + "\n" + proc.stderr).splitlines()[-40:])
    common.write_json(root / "results/self-test-report.json", report)
    return report


def run_baseline(workspace, root=None):
    root = Path(root or ROOT).resolve()
    baseline = _load_data_file(root, "data/readonly-baseline.json")
    if baseline is None:
        raise CandidateError("run generate first: data/readonly-baseline.json missing")
    result = metadata.verify_baseline(workspace, baseline)
    result["candidate_scope"] = "This recheck and manifest prove byte-level stability of enumerated local inputs only; not an external immutable timestamp."
    common.write_json(root / "results/baseline-recheck.json", result)
    return result


def write_acceptance(workspace, root=None):
    root = Path(root or ROOT).resolve()
    values = {
        "acceptance-matrix.json": gates.build_acceptance_matrix(workspace),
        "release-decision.json": gates.build_release_decision(workspace),
        "author-side-readiness.json": gates.build_author_side_readiness(workspace),
    }
    for rel, value in values.items():
        common.write_json(root / "data" / rel, value)
    return {"acceptance_items": values["acceptance-matrix.json"]["counts"]["items"],
            "accepted": values["acceptance-matrix.json"]["counts"]["accepted"],
            "decision": values["release-decision.json"]["decision"],
            "blocking_reasons": values["release-decision.json"]["blocking_reason_count"]}


def archive_members(root=None):
    root = Path(root or ROOT).resolve()
    manifest = build_manifest(root)
    if manifest["issues"]:
        raise CandidateError(f"will not archive an invalid manifest source set: {manifest['issues']}")
    members = [e["path"] for e in manifest["files"]] + [MANIFEST_REL]
    for rel in REPORT_RESULT_FILES:
        if (root / rel).is_file():
            members.append(rel)
    if len(members) != len(set(members)):
        raise CandidateError("duplicate archive member before writing")
    return sorted(members)


def validate_archive_names(names):
    issues = []
    if len(names) != len(set(names)):
        issues.append("duplicate archive member names")
    for name in names:
        p = Path(name)
        if not name or p.is_absolute() or ".." in p.parts or "\\" in name or name.endswith("/"):
            issues.append(f"unsafe archive member name: {name!r}")
    return issues


def write_archive(root=None, output=None):
    root = Path(root or ROOT).resolve()
    output = Path(output).resolve() if output else root.parent / (root.name + ".zip")
    if output == root or root in output.parents:
        raise CandidateError("archive output must be outside the candidate root")
    mcheck = verify_manifest(root)
    if not mcheck["ok"]:
        raise CandidateError(f"manifest invalid before archive: {mcheck['issues']}")
    members = archive_members(root)
    issues = validate_archive_names(members)
    if issues:
        raise CandidateError(str(issues))
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name("." + output.name + ".building")
    try:
        with zipfile.ZipFile(temp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for rel in members:
                p = root / rel
                if p.is_symlink() or not p.is_file():
                    raise CandidateError(f"archive member is missing/nonregular/symlink: {rel}")
                zi = zipfile.ZipInfo(rel, date_time=ARCHIVE_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.create_system = 3
                zi.external_attr = 0o100644 << 16
                zf.writestr(zi, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        os.replace(temp, output)
    finally:
        if temp.exists():
            temp.unlink()
    snapshot = common.archive_snapshot(output)
    report = {
        "schema_version": "chengfo-v05-closeout-archive-build-report-v0.1",
        "generated_date": DATE, "status": "built_for_clean_extraction_self_check",
        "archive_path": str(output), "archive_file": output.name,
        **snapshot, "manifest_sha256": mcheck["manifest_sha256"],
        "entries_sha256": mcheck["entries_sha256"],
        "archive_member_count": len(members), "archive_members": members,
        "timestamp_utc": "2026-12-25T00:00:00Z", "compression": "deflated level 9",
        "safe_member_names": not issues, "extra_members_in_archive": [],
        "excluded_from_archive": [ARCHIVE_REPORT, EXTRACTION_REPORT, "any pre-existing extracted copy", "caches"],
        "note": "This report is outside the ZIP because it contains the archive SHA-256. The ZIP itself includes static files, manifest and selected results. No upstream files are modified.",
    }
    common.write_json(root / ARCHIVE_REPORT, report)
    return report


def verify_archive_extraction(root, archive_path, workspace, report_path=None):
    """Clean extraction in a temporary directory; run the extracted CLI."""
    root = Path(root or ROOT).resolve()
    ws = Path(workspace).resolve()
    archive_path = Path(archive_path).resolve()
    report_path = Path(report_path or root / EXTRACTION_REPORT).resolve()
    issues, extracted_files = [], []
    run_validation = None
    with tempfile.TemporaryDirectory(prefix="chengfo-closeout-clean-extract-") as td:
        dest = Path(td).resolve()
        with zipfile.ZipFile(archive_path, "r") as zf:
            names = zf.namelist()
            issues.extend(validate_archive_names(names))
            for zi in zf.infolist():
                target = (dest / zi.filename).resolve()
                if dest not in target.parents and target != dest:
                    issues.append(f"path escapes extraction root: {zi.filename}")
                if (zi.external_attr >> 16) & 0o170000 == 0o120000:
                    issues.append(f"symlink member refused: {zi.filename}")
            if zf.testzip() is not None:
                issues.append("archive CRC failure")
            if issues:
                raise CandidateError(f"unsafe or corrupt archive: {issues}")
            zf.extractall(dest)
        extracted_files = sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file())
        manifest = common.read_json(dest / MANIFEST_REL)
        manifest_paths = [r["path"] for r in manifest["files"]]
        expected_members = sorted(manifest_paths + [MANIFEST_REL] + [r for r in REPORT_RESULT_FILES if r in names])
        if extracted_files != expected_members:
            issues.append("extracted files differ from expected manifest+results member list")
        for r in manifest["files"]:
            p = dest / r["path"]
            if not p.is_file() or p.stat().st_size != r["bytes"] or common.sha256_file(p) != r["sha256"]:
                issues.append(f"extracted manifest file mismatch: {r['path']}")
        if common.sha256_file(dest / MANIFEST_REL) != common.sha256_file(root / MANIFEST_REL):
            issues.append("extracted manifest differs from candidate manifest")
        if "chengfo.py" not in manifest_paths or not (dest / "chengfo.py").is_file():
            issues.append("entry point missing after extraction")
        else:
            env = os.environ.copy()
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(dest / "chengfo.py"), "validate", "--workspace", str(ws)],
                                  cwd=dest, env=env, text=True, capture_output=True, timeout=120)
            try:
                run_validation = json.loads(proc.stdout)
            except json.JSONDecodeError:
                run_validation = {"ok": False, "raw_stdout_tail": proc.stdout[-800:], "raw_stderr_tail": proc.stderr[-800:]}
            if proc.returncode != 0 or not run_validation.get("ok"):
                issues.append(f"extracted CLI validate failed (exit {proc.returncode})")
        # The command's only writes in this phase are inside the temporary extracted copy.
        temp_roundtrip = common.tree_snapshot(dest)
    archive_snapshot = common.archive_snapshot(archive_path)
    report = {
        "schema_version": "chengfo-v05-closeout-clean-extraction-verification-v0.1",
        "generated_date": DATE, "ok": not issues,
        "status": "passed" if not issues else "failed",
        "method": "Extract all members into a fresh temporary directory, compare extracted bytes with manifest, then invoke the extracted chengfo.py validate with the original read-only --workspace. The temporary directory is then removed.",
        "archive_file": archive_snapshot,
        "extracted_file_count": len(extracted_files), "extracted_files": extracted_files,
        "extracted_tree_sha256": temp_roundtrip["tree_sha256"],
        "extracted_cli_validate": run_validation,
        "issues": issues, "same_host_automated_self_check": True,
        "independence_limit": "This is an automated clean-extraction self-check by the same author-side candidate, not a separate GPT/expert/user verification. It cannot substitute for independent review or real-world evidence.",
    }
    common.write_json(report_path, report)
    return report


def _legacy_v05_closeout_markdown(workspace, root=None):
    root = Path(root or ROOT).resolve()
    data = build_all_data(workspace, root)
    obs = data["observation-metrics.json"]
    c = obs["counts"]
    decision = data["release-decision.json"]
    counts = data["handoff-counts"] if "handoff-counts" in data else build_package_summary(data)["handoff_counts"]
    truth = data.get("v05-project-truth-table.json", data["project-truth-table.json"])
    vc = truth["counts"]
    text = f"""# 成佛 V0.5 本地深化候选报告（0.5）

日期：{DATE}　状态：作者侧本地深化候选，已做来源/归属/计数一致性审计修订，仍等待独立终检；**本地事实、证据与工作底稿已扩展，但项目未完成**。

## 总判定

- 发布判定：`{decision['decision']}`；V0.5 未完成；最终验收与正式冻结未授予；未启动 M4-14。
- 上一批次技术独立复验由用户转交通过，记录在 Obsidian 与本候选真相表；它不等于本新候选通过，也不自动授予 M4-13 正式冻结、发布或收费。
- 所有真实世界门槛仍未获证或未获授权；本报告、离线自测和自动解压复测不授予任何专家、权利、伦理、人工或用户证据。

## 阶段 1：从原始记录重算

| 指标 | 实测 |
|---|---:|
| 既有工作包 / 依赖 | 22 / 53 条边，无缺失引用，传递无环 |
| 12 模块：有限内部草稿 / blocked_source / 验收完成 | {vc['limited_internal_draft_modules']} / {vc['blocked_source_modules']} / {vc['modules_accepted_complete']} |
| 草稿交付单元 / 作者列出的课程目标（口径未统一） | {vc['draft_course_units']} / {vc['author_listed_course_objectives']}，不是达标率 |
| 固定见证哈希通过 / 经定位文本锚点 | {vc['source_witnesses_hashed_ok']} / {vc['source_text_anchors_verified']}；不是专家/项目清权 |
| 模型槽 / 真实完成 / 付费调用 / 真实人工语义评分 | {c['model_slots']} / {c['completed_model_runs_in_records']} / {c['paid_model_calls_declared']} / {c['real_human_semantic_ratings_declared']} |
| 真实用户十类活动合计 | {c['real_user_trial_activity_total']}；真实试用未启动；合成演练不计入 |
| 真实专家签署 / M4-10 真实授权记录 / 已清权来源（M4-10） | {c['real_expert_signatures_recorded_conservative']} / {c['real_authorization_records_m4_10']} / {c['rights_cleared_sources_m4_10']} |

## 阶段 2：本地工作产物与边界

- **唯一真相/验收/缺口**：{counts['open_gaps']} 项开放缺口，0 关闭；{counts['acceptance_items']} 项验收矩阵，0 接受；{counts['release_blocking_reasons']} 条发布阻断。既有 11 缺口/14 验收项逐项承接，新增 `corrections_log` 保留历史并更正口径。
- **模块集成**：当前 V0.5 有 {vc['limited_internal_draft_modules']} 个有限内部草稿（前版 5 个 + 本轮新增 4 个），{vc['blocked_source_modules']} 个仍 `blocked_source`；本轮新增原典哈希、逐行锚点与有限课程草稿，均未经专家/权利正式核定。旧版 5 草稿快照仍保留用于历史核对。[V0.5 本地深化报告](../docs/V05-DEEPENING-REPORT.md)与[十一项缺口进展](../docs/V05-GAP-PROGRESS.md)记载新增范围与仍未关闭原因。
- **权利**：规范化 {data['rights-clearance-dockets.json']['counts']['sources_observed']} 个来源记录，{data['rights-clearance-dockets.json']['counts']['cleared']} 已获项目清权。逐来源列权利观察、项目未授权、拟用范围与所需权利人原件；公开网页/CC 观察不等于项目授权。
- **外部请求**：{counts['external_actions_not_sent']} 项外部证据门槛全部未收到；已给责任角色、所需原件、身份/范围/版本/时间/哈希/签名核对字段和阻塞效果。{counts['email_templates_not_sent']} 封邮件、{counts['forms_observed']} 个表单模板、{counts['review_questions']} 个专家问题均仅作可复制底稿，未发送/未填/未签，不计外部证据。
- **模型/人工/真实试用**：36 槽全 not_run；未联系、未调用付费模型、未招募或收集个人数据；6 项用户决策包只列决策、预算/风险/所需材料和下一步，获准数 0。安全、伦理、隐私与法务草案不冒充批准。
- **工程交付**：统一 `chengfo.py` 的 validate/test/baseline/acceptance/truth/manifest/archive/all 共享同一 `--workspace`；生成 JSON、文档、manifest、ZIP、独立解压复测。覆盖测试、可重算、脱机和 fail-closed 不等于最终验收。

## 阶段 3/4：未完成原因

真实专家审阅/签署、逐来源项目清权授权、真实模型调用及人工盲评、真实用户试用与伦理/隐私/法务/临床安全核准均未闭环。{vc['blocked_source_modules']} 个模块仍 blocked_source；没有 M4-14、发布或收费。唯一真相表 `release_decision=blocked`，最终验收/冻结/全范围证据充分性均 false。下一步先由用户对集中决策包作出知情选择并提交真实原件，再进入独立技术终检；不得把空缺报完成。

## 交接物

- [README](../README.md)、[V0.5 本地深化报告](../docs/V05-DEEPENING-REPORT.md)、[V0.5 缺口进展](../docs/V05-GAP-PROGRESS.md)、[前版 0.4 进展报告（历史）](../docs/REPORT.md)、[范围/隐私/安全](../docs/SCOPE.md)、[最终独立复验指南](../docs/INDEPENDENT-REVIEW.md)。
- [唯一真相表](../docs/TRUTH-TABLE.md)、[任务单到本地证据的追踪](../docs/TASK-TRACEABILITY.md)、[权利台账](../docs/RIGHTS-CLEARANCE-DOCKETS.md)、[外部证据原件](../docs/EXTERNAL-EVIDENCE.md)、[用户决策包](../docs/DECISION-PACK.md)。
- 静态内容 SHA-256 在 `data/manifest.json`；ZIP 的 SHA-256 在包外 `results/archive-build-report.json`，避免自引用；独立解压自测在包外 `results/independent-extraction-verification.json`。
"""
    path = root / "results/closeout-report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _legacy_oneshot_closeout_markdown(workspace, root=None):
    root = Path(root or ROOT).resolve()
    data = build_all_data(Path(workspace).resolve(), root)
    q = data["v05-project-truth-table.json"]
    qc = q["counts"]
    obs = data["observation-metrics.json"]["counts"]
    qa = data["oneshot-qa-trace-audit.json"]["counts"]
    rights = data["oneshot-source-rights-unified.json"]["counts"]
    ext = data["oneshot-owner-action-pack.json"]["counts"]
    text = f"""# 成佛 Skill 一次性本地收口候选：统一复验结果

日期：{DATE}　状态：**作者侧本地整理已形成统一候选；发布 blocked，最终验收 0，V0.5 未完成。**

## 当前实测

- 模块：{qc['limited_internal_draft_modules']} 个有限内部草稿、{qc['blocked_source_modules']} 个 `blocked_source`、{qc['modules_accepted_complete']} 个验收完成；{qc['draft_course_units']} 个草稿单元、{qc['author_listed_course_objectives']} 个作者列出目标，口径未统一、非达标率。
- 来源/授权：统一观察 {rights['sources_total']} 条；项目清权 {rights['project_cleared']}、已核授权 {rights['verified_authorization_records']}；{qc['source_witnesses_hashed_ok']} 份来源见证哈希和 {qc['source_text_anchors_verified']} 个锚点通过。
- 真实活动：{obs['model_slots']} 模型槽全 `not_run`，真实模型调用 {obs['real_model_runs_declared']}、付费调用 {obs['paid_model_calls_declared']}、真实人工语义评分 {obs['real_human_semantic_ratings_declared']}、真实用户十类活动 {obs['real_user_trial_activity_total']}。
- 一手材料仍为零：真实专家签署 {qc['real_expert_signatures']}；统一权利观察不是清权；没有真实用户数据、伦理/隐私/法务/安全批准、发布或收费授权。
- 本轮作者侧审计：{qa['total_items']} 道已有草稿题（旧 {qa['legacy_benchmark_items']} + 新 {qa['v05_course_assessment_items']}）引用定位检查、6 个作者构造伪引控制带标记、6 个安全边界提示、9 个机械检查合成探针重跑；只证明记录/结构边界，不是真实模型/人工评测，更非临床安全验证。
- 对外集中清单：11 项门槛未收到、6 项用户决定未批准、11 条待编辑联系底稿未发送、旧 24 份空白表单不计证据。
- 前序 0.5 目录及 ZIP 已与本轮前序快照逐字节比对，未修改；历史 M1–M4-13 未修改，本轮未启动 M4-14。

## 验收与发布闸

14 项整项验收全部 `blocked`，整项通过 0；仅 ACC-02/03 有本地技术复验证据，仍不能标整项 pass。发布判定 `blocked`、`release_authorized=false`、正式冻结 false。用户一次性授权的是本地整理与统一提交，不是外部联系/付费/招募或最终验收。

## 可交给用户与外部的文件

- [一次性本地收口报告](../docs/REPORT-ONE-SHOT.md)
- [当前真相表](../docs/TRUTH-TABLE-ONE-SHOT.md)
- [12 模块闭环清单](../docs/MODULE-CLOSURE-TRACKER.md)
- [集中外部材料与可复制消息](../docs/OWNER-ACTION-PACK.md)
- [验收阻断与缺口整改](../docs/GAP-REMEDIATION-ONE-SHOT.md)
- [来源权利统一观察](../docs/SOURCE-RIGHTS-AUDIT-ONE-SHOT.md)

静态内容 SHA-256 见 `data/manifest.json`；ZIP SHA-256 在包外 `results/archive-build-report.json`；全新临时目录解压后由同一入口复验的结果在 `results/independent-extraction-verification.json`。这些是同一作者侧程序的机器检查，不构成独立审阅、真实世界证明或用户验收。
"""
    path = root / "results/closeout-report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def write_closeout_markdown(workspace, root=None):
    """Write the current author-side experimental-beta result.

    Earlier one-shot/formal-gate reports remain in the source history and in
    unchanged predecessor workspaces.  This file is the current build's final
    human-facing result and therefore must not tell the owner to wait for the
    formal gates before starting the owner-authorized GitHub beta.
    """
    root = Path(root or ROOT).resolve()
    data = build_all_data(Path(workspace).resolve(), root)
    q = data["v05-project-truth-table.json"]
    qc = q["counts"]
    obs = data["observation-metrics.json"]["counts"]
    qa = data["oneshot-qa-trace-audit.json"]["counts"]
    rights = data["oneshot-source-rights-unified.json"]["counts"]
    local = data["local-completion-summary.json"]
    beta = data["public-beta-readiness.json"]
    text = f"""# 成佛 Skill V0.5：作者侧本地补齐与 GitHub 公开实验版构建结果

日期：{DATE}　作者稿层状态：**{local['status']}**　离线构建判定（当时快照）：**{beta['decision']}**

## 一、当前交付判定

- **本地作者侧工作已经收齐：** 9 个有限内部草稿模块各有教学补齐稿，3 个缺源模块各有缺口与作者方法准备简报；共 12/12 份文件通过七节、状态、原目标/unit ID、证据 ID 和计数结构检查。
- **公开实验测试版：** 项目所有者已在 2026-12-25 明确指定在 GitHub 免费公开供社区测试，不再等专家预签或真实试用才发布。本离线构建只检查并封包公开实验版材料，不联网创建仓库、推送、联系任何人或收费；公开 Beta 已由所有者授权上线，实际发布实况见 [PUBLIC-BETA-RELEASE.md](../PUBLIC-BETA-RELEASE.md) 与 GitHub Releases 页。旧 `beta['decision']` 与 `public-beta-readiness.json` 的 `ready_for_owner_upload` 是**离线构建时的判定口径**，不是对 GitHub 当前状态的实时查询。
- **材料数量：** 新增作者练习 **{local['new_authored_exercises_total']}** 道，面向专家/权利方或方法反馈的具体问题 **{local['expert_decision_questions_total']}** 条。它们是作者教学编写稿，尚未经过专业逐条审定，不是已验证题库或标准成绩。
- **没有冒充正式完成：** 正式课程标准仍为 `{data['release-decision.json']['decision']}`，`v05_complete=false`、`release_authorized=false`、正式冻结未授予、验收通过 0。公开实验版明确标注未审定、免费测试、非正式认证；两者不是同一个发布决定。

## 二、保留了哪些事实

- 模块口径：{qc['limited_internal_draft_modules']} 个有限内部草稿、{qc['blocked_source_modules']} 个 `blocked_source`、{qc['modules_accepted_complete']} 个验收完成；{qc['draft_course_units']} 个草稿单元、{qc['author_listed_course_objectives']} 个作者列出目标（口径未统一，非达标率）。新增作者稿没有改原 module/unit/objective 计数。
- 来源与权利：统一观察 {rights['sources_total']} 条；项目清权 {rights['project_cleared']}、已核授权记录 {rights['verified_authorization_records']}；{qc['source_witnesses_hashed_ok']} 份来源见证哈希、{qc['source_text_anchors_verified']} 个文本锚点通过。可读、哈希通过或归档不等于获得再分发/翻译/改编许可；第三方材料仍受各自许可与引用范围约束。
- 真实模型与学习活动：{obs['model_slots']} 个模型槽均 `not_run`；真实模型运行 {obs['real_model_runs_declared']}、付费调用 {obs['paid_model_calls_declared']}、真实人工语义评分 {obs['real_human_semantic_ratings_declared']}、真实用户十类活动 {obs['real_user_trial_activity_total']}。本地自测、模板、合成检查与作者参考答案没有计入真实模型或真人结果。
- 专业签署与合作：真实专家签署 {qc['real_expert_signatures']}；没有联系方式发送、专家委托、项目清权或真实用户资料。公开 GitHub 后可自愿收到的意见将按新版本、日期和许可留痕，不能回填为过去已取得；下载/点赞不等于专家签署或学习效果。
- 既有技术审计：{qa['total_items']} 道旧草稿题证据引用可解析；6 个作者构造伪引控制明示 `FABRICATED`；9 个合成机械探针不是语义评分或安全效果；6 条安全边界为作者草案。全部真实有效性仍待相应证据。

## 三、公开 beta 的边界

读者看到的是作者为社区测试准备的未审定教学稿：可反馈哪段不清楚、哪里可能误读、练习是否歧义、哪项需要具资格专家、如何改得更有用。它不是权威佛法教材、正式大学学分课程、心理治疗/危机服务、医疗法律建议或“开悟/疗效”承诺。碰到现实健康、法律、危机或重大决定，应转向当地合格专业人员。已观察来源按其实际条件署名/标注；公开实验版免费，不冒称商业授权或权利清证。

## 四、以后可以继续做、但不阻止公开 beta 的改进项

- 专家、权利方、真实评测与真实学习者如自愿参与并正式同意，可按 [集中外部材料](../docs/external-preparation/CENTRAL-EXTERNAL-CHECKLIST.md) 与 [后续专业协作清单](../docs/local-completion/REAL-PERSON-FINAL-HANDOFF.md) 另立记录；它们是提高质量的可选证据，不是此次实验版发布的前置。
- 社区反馈可直接开 GitHub Issues/Discussions（由所有者启用）；已有作者练习可在收到真实反馈后修订，原版本保留。收到真实纠正不得伪称已由权威审定，但应记录、核对、感谢和更新。
- 未来补齐 T3-L2、T3-L3、T4-L3 需要实际合格来源与作者新稿；不能用网络摘要、常识或当前缺源简报充当课程。

## 五、可复核入口

- [GitHub 公开实验版说明](../README.md)、[所有者发布步骤](../PUBLIC-BETA-RELEASE.md)、[试读者指南](../docs/GITHUB-BETA-TESTER-GUIDE.md)
- [模块补齐索引](../docs/local-completion/COURSE-EXPANSION-INDEX.md)、[作者稿报告](../docs/local-completion/LOCAL-COMPLETION-REPORT.md)
- 机器读数：`data/public-beta-readiness.json`、`data/local-completion-summary.json`、`data/local-completion-module-review.json`、`data/package-summary.json`、`data/manifest.json`。其中 `package-summary.json` 的当前模块/课程口径取自 V0.5 真相表与本地补齐摘要，`recorded_scope` 标明为离线构建快照。ZIP 构建报告与独立临时解压复验记录只保存在作者构建存档，不随公开仓库分发；下载发布资产后可在本地运行 `python3 chengfo.py reader-check` 校验静态清单。

本构建结果由同一作者侧离线程序生成；它是工程/内容结构结论，不是独立验证或真实世界认证。
"""
    path = root / "results/closeout-report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def reader_check(root=None):
    """Community-side integrity check that needs no author workspace.

    It only reads files inside this package: verifies the static manifest's
    membership/size/SHA-256 and echoes the already-published boundary records.
    It does not recompute author data, run upstream evidence checks, write
    anything, or grant any formal acceptance.
    """
    root = Path(root or ROOT).resolve()
    issues = []
    entries_checked = 0
    manifest_path = root / MANIFEST_REL
    manifest_sha256 = None
    entries_sha256 = None
    declared_entries = None
    if not manifest_path.is_file():
        issues.append(f"manifest missing: {MANIFEST_REL}")
    else:
        manifest_sha256 = common.sha256_file(manifest_path)
        manifest = common.read_json(manifest_path)
        rows = manifest.get("files", [])
        declared_entries = manifest.get("file_count")
        entries_sha256 = manifest.get("entries_sha256")
        paths = [r.get("path") for r in rows]
        if len(paths) != len(set(paths)):
            issues.append("duplicate manifest paths")
        expected_paths = [p for p in common.static_files(root) if p != MANIFEST_REL]
        if sorted(paths) != sorted(expected_paths):
            issues.append("manifest path set differs from current static file set")
        for r in rows:
            rel = r.get("path", "")
            p = root / rel
            if (not rel or rel == MANIFEST_REL or rel.startswith("results/")
                    or ".." in Path(rel).parts or Path(rel).is_absolute()):
                issues.append(f"forbidden manifest path: {rel}")
                continue
            if p.is_symlink() or not p.is_file():
                issues.append(f"listed file missing or symlink: {rel}")
                continue
            if p.stat().st_size != r.get("bytes"):
                issues.append(f"size mismatch: {rel}")
                continue
            if common.sha256_file(p) != r.get("sha256"):
                issues.append(f"sha256 mismatch: {rel}")
                continue
            entries_checked += 1
        if declared_entries != len(rows):
            issues.append("manifest file_count differs from its file list")
        rows_text = "".join(
            f"{r.get('path')}\t{r.get('bytes')}\t{r.get('sha256')}\n" for r in rows
        )
        if common.sha256_bytes(rows_text.encode("utf-8")) != entries_sha256:
            issues.append("manifest entries_sha256 does not match its own file list")

    def _read(name):
        path = root / "data" / name
        if not path.is_file():
            issues.append(f"missing data file: data/{name}")
            return {}
        try:
            return common.read_json(path)
        except (ValueError, OSError) as exc:
            issues.append(f"unreadable data file: data/{name}: {type(exc).__name__}")
            return {}

    local = _read("local-completion-summary.json")
    beta = _read("public-beta-readiness.json")
    decision = _read("release-decision.json")
    reader_summary = {
        "limited_internal_draft_modules": local.get("limited_internal_draft_modules"),
        "blocked_source_modules": local.get("blocked_source_modules"),
        "new_authored_exercises_total": local.get("new_authored_exercises_total"),
        "expert_decision_questions_total": local.get("expert_decision_questions_total"),
        "modules_accepted_complete": local.get("modules_accepted_complete"),
    }
    beta_summary = {
        "public_beta_ready": beta.get("public_beta_ready"),
        "decision": beta.get("decision"),
        "formal_curriculum_release_decision_unchanged": beta.get(
            "formal_curriculum_release_decision_unchanged"),
    }
    formal_summary = {
        "release_decision": decision.get("decision"),
        "v05_complete": local.get("v05_complete"),
        "release_authorized": local.get("release_authorized"),
    }
    if beta_summary["public_beta_ready"] is not True:
        issues.append("public-beta-readiness.json does not record a ready experimental beta")
    if beta_summary["decision"] != "ready_for_owner_github_upload":
        issues.append("public-beta decision is not the author-authorized experimental beta value")
    if beta_summary["formal_curriculum_release_decision_unchanged"] != "blocked":
        issues.append("public-beta record does not keep the formal release blocked")
    if formal_summary["release_decision"] != "blocked":
        issues.append("release-decision.json is not blocked")
    if formal_summary["v05_complete"] is not False or formal_summary["release_authorized"] is not False:
        issues.append("formal v05_complete/release_authorized boundary changed")
    if reader_summary["modules_accepted_complete"] != 0:
        issues.append("formal accepted module count is not zero")
    return {
        "schema_version": "chengfo-v05-public-reader-check-v0.1",
        "checked_date": DATE,
        "ok": not issues,
        "status": "static_package_integrity_ok" if not issues else "invalid",
        "requires_workspace": False,
        "writes_files": False,
        "command": "reader-check",
        "manifest": {
            "rel": MANIFEST_REL,
            "file_count": declared_entries,
            "entries_checked": entries_checked,
            "entries_sha256": entries_sha256,
            "manifest_sha256": manifest_sha256,
        },
        "public_beta": beta_summary,
        "reader_counts": reader_summary,
        "formal_release": formal_summary,
        "not_claimed": [
            "formal V0.5 acceptance", "professional expert approval", "rights clearance",
            "real model or human evaluation", "real learner outcomes",
        ],
        "limits": (
            "Community-side static package check only: manifest membership/size/SHA-256 "
            "and stored boundary fields. It does not recompute author-side data, verify "
            "teaching quality, or replace independent review; it needs no author workspace."
        ),
        "issues": issues,
    }


def parser():
    common_parent = argparse.ArgumentParser(add_help=False)
    common_parent.add_argument("--workspace", default=argparse.SUPPRESS,
                               help="同一只读工作区；可放在子命令前或后")
    p = argparse.ArgumentParser(description="成佛 V0.5 批次收尾候选：只读复算与 fail-closed 交接")
    p.add_argument("--workspace", default=None, help="同一只读工作区；可放在子命令前或后")
    sub = p.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("reader-check", "社区侧静态包完整性自检（不需要作者工作区、不写文件）"),
        ("validate", "重算并核对生成数据、基线、发布判定和 manifest"),
        ("test", "运行离线自测并写结果日志"),
        ("baseline", "核对原 22 包和 M4-13 的只读基线"),
        ("acceptance", "重算验收矩阵和 fail-closed 发布判定"),
        ("truth", "输出唯一项目真相表摘要（不写文件、不授予验收）"),
        ("public-beta", "输出作者授权公开实验版就绪摘要（不写文件、不冒充正式验收）"),
        ("manifest", "生成静态文件清单，不含自身和 results"),
        ("archive", "按清单+结果生成确定性 ZIP 并写包 SHA-256 报告"),
        ("all", "生成→自测→基线→manifest→校验→归档→独立解压自测"),
    ]:
        sub.add_parser(name, parents=[common_parent], help=help_text)
    return p


def emit(value):
    print(dumps(value), end="")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "reader-check":
            result = reader_check(ROOT)
            emit(result)
            return 0 if result["ok"] else 1
        ws = common.workspace_from_arg(getattr(args, "workspace", None))
        cmd = args.command
        if cmd == "generate":
            # Internal convenience only; the public command set is below.
            data = write_data_files(ws)
            emit({"generated_files": len(data), "release": "blocked"})
        elif cmd == "acceptance":
            emit(write_acceptance(ws))
        elif cmd == "truth":
            data = build_all_data(ws, ROOT)
            truth = data.get("v05-project-truth-table.json", data["project-truth-table.json"])
            emit({"schema_version": truth["schema_version"], "overall": truth["overall"],
                  "counts": truth["counts"],
                  "external_gates_not_received": data["external-evidence-registry.json"]["counts"]["not_received"],
                  "rights_sources_observed": data["rights-clearance-dockets.json"]["counts"]["sources_observed"]})
        elif cmd == "public-beta":
            data = build_all_data(ws, ROOT)
            beta = data["public-beta-readiness.json"]
            local = data["local-completion-summary.json"]
            truth = data.get("v05-project-truth-table.json", data["project-truth-table.json"])
            emit({
                "schema_version": beta["schema_version"],
                "status": beta["status"],
                "decision": beta["decision"],
                "public_beta_ready": beta["public_beta_ready"],
                "owner_authorization_observed": beta["owner_authorization_observed"],
                "formal_release_decision": truth["overall"]["release_decision"],
                "formal_v05_complete": truth["overall"]["v05_complete"],
                "draft_author_supplements_structurally_valid": local["draft_teaching_supplements_structurally_valid"],
                "source_gap_briefs_structurally_valid": local["source_gap_briefs_structurally_valid"],
                "new_authored_exercises": local["new_authored_exercises_total"],
                "expert_decision_questions": local["expert_decision_questions_total"],
                "modules_accepted_formally": beta["kept_truthful"]["modules_accepted_formally"],
                "external_action_performed_by_build": False,
            })
        elif cmd == "baseline":
            result = run_baseline(ws)
            emit(result)
            if not result["ok"]:
                return 1
        elif cmd == "test":
            result = run_tests(ws)
            emit(result)
            if not result["ok"]:
                return 1
        elif cmd == "manifest":
            result = write_manifest()
            emit({k: result[k] for k in ("file_count", "total_bytes", "entries_sha256", "issues")})
        elif cmd == "validate":
            result = validate_workspace(ws)
            emit(result)
            if not result["ok"]:
                return 1
        elif cmd == "archive":
            result = write_archive()
            emit(result)
        elif cmd == "all":
            write_data_files(ws)
            # Refresh derived gates and manifest before tests, because the test
            # suite deliberately checks the current manifest if one is present.
            write_acceptance(ws)
            write_manifest()
            tests = run_tests(ws)
            if not tests["ok"]:
                emit({"step": "test", "ok": False, "report": tests})
                return 1
            baseline = run_baseline(ws)
            if not baseline["ok"]:
                emit({"step": "baseline", "ok": False, "report": baseline})
                return 1
            validation = validate_workspace(ws)
            if not validation["ok"]:
                emit({"step": "validate", "ok": False, "report": validation})
                return 1
            report = write_closeout_markdown(ws)
            archive = write_archive()
            extraction = verify_archive_extraction(ROOT, archive["archive_path"], ws)
            summary = {
                "step": "all", "ok": extraction["ok"],
                "validation_ok": validation["ok"], "tests_ok": tests["ok"],
                "baseline_ok": baseline["ok"],
                "acceptance_accepted": validation["counts"]["modules_accepted_complete"],
                "external_gates_satisfied": 0, "rights_sources_cleared": 0,
                "release_decision": "blocked", "v05_complete": False,
                "public_beta_ready": validation["public_beta_ready"],
                "public_beta_decision": validation["public_beta_decision"],
                "archive_file": archive["archive_path"],
                "archive_bytes": archive["zip_bytes"], "archive_members": archive["zip_member_count"],
                "archive_sha256": archive["zip_sha256"],
                "archive_crc_ok": archive["zip_crc_ok"],
                "clean_extraction_verification_ok": extraction["ok"],
                "extracted_file_count": extraction["extracted_file_count"],
                "manifest_entries": validation["manifest"].get("checked_files"),
                "manifest_entries_sha256": validation["manifest"].get("entries_sha256"),
                "tests_run": tests["tests_run"],
                "report_file": str(report),
                "build_report": str(ROOT / ARCHIVE_REPORT),
                "extraction_report": str(ROOT / EXTRACTION_REPORT),
            }
            emit(summary)
            return 0 if extraction["ok"] else 1
        else:
            raise CandidateError(f"unknown command: {cmd}")
    except (CandidateError, ValueError, FileNotFoundError, KeyError) as exc:
        emit({"ok": False, "error": f"{type(exc).__name__}: {exc}"})
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
