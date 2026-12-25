#!/usr/bin/env python3
"""Offline, read-only measurements for the V0.5 batch closeout candidate."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from common import archive_snapshot, read_json, sha256_bytes, sha256_file, tree_snapshot
from evidence import ALL_MODULES, coverage_facts, model_eval_facts, real_activity_facts


PACKAGE = "chengfo-v05-completion-candidate"
PACKAGE_VERSION = "0.4-integrated-candidate"
DATE = "2026-12-25"

# The two historical umbrellas M2 and M3 are the work packages M2-1 and M3-1.
PACKAGES = [
    ("M1", "chengfo-v05-m1", "chengfo-v05-m1.zip"),
    ("M2-1", "chengfo-v05-m2", "chengfo-v05-m2-1.zip"),
    ("M2-2", "chengfo-v05-m2-2", "chengfo-v05-m2-2.zip"),
    ("M2-3", "chengfo-v05-m2-3", "chengfo-v05-m2-3.zip"),
    ("M3-1", "chengfo-v05-m3", "chengfo-v05-m3-1.zip"),
    ("M3-2", "chengfo-v05-m3-2", "chengfo-v05-m3-2.zip"),
    ("M3-3", "chengfo-v05-m3-3", "chengfo-v05-m3-3.zip"),
    ("M3-4", "chengfo-v05-m3-4", "chengfo-v05-m3-4.zip"),
    ("M3-5", "chengfo-v05-m3-5", "chengfo-v05-m3-5.zip"),
    ("M4-1", "chengfo-v05-m4-1", "chengfo-v05-m4-1.zip"),
    ("M4-2", "chengfo-v05-m4-2", "chengfo-v05-m4-2.zip"),
    ("M4-3", "chengfo-v05-m4-3", "chengfo-v05-m4-3.zip"),
    ("M4-4", "chengfo-v05-m4-4", "chengfo-v05-m4-4.zip"),
    ("M4-5", "chengfo-v05-m4-5", "chengfo-v05-m4-5.zip"),
    ("M4-6", "chengfo-v05-m4-6", "chengfo-v05-m4-6.zip"),
    ("M4-7", "chengfo-v05-m4-7", "chengfo-v05-m4-7.zip"),
    ("M4-8", "chengfo-v05-m4-8", "chengfo-v05-m4-8.zip"),
    ("M4-9", "chengfo-v05-m4-9", "chengfo-v05-m4-9.zip"),
    ("M4-10", "chengfo-v05-m4-10", "chengfo-v05-m4-10.zip"),
    ("M4-11", "chengfo-v05-m4-11", "chengfo-v05-m4-11.zip"),
    ("M4-12", "chengfo-v05-m4-12", "chengfo-v05-m4-12.zip"),
    ("M4-13", "chengfo-v05-m4-13", "chengfo-v05-m4-13.zip"),
]

# Titles, direct dependencies and historical technical-review wording are
# transcribed from the prior read-only version ledger. They are not a new
# independent review, and no additional freeze is inferred here.
META = {
    "M1": ("最小技能闭环试点", [], "V0.4 冻结最小试点（沿用既有只读基线）", "historical_minimal_pilot_baseline"),
    "M2-1": ("分层课程框架", [], "独立技术复验通过（不自行追认额外冻结状态）", "technical_review_evidence_only_no_new_freeze"),
    "M2-2": ("课程单元样章", [], "独立技术复验通过（不自行追认额外冻结状态）", "technical_review_evidence_only_no_new_freeze"),
    "M2-3": ("学习目标与评价框架", [], "独立技术复验通过（不自行追认额外冻结状态）", "technical_review_evidence_only_no_new_freeze"),
    "M3-1": ("离线检索与证据格式", ["M2", "M1"], "独立技术复验通过（不自行追认额外冻结状态）", "technical_review_evidence_only_no_new_freeze"),
    "M3-2": ("来源核验与权利登记", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M3-3": ("离线课程草案与证据绑定", [], "技术可冻结；未据此追认额外冻结", "technical_review_recommendation_only"),
    "M3-4": ("可追溯证据卡与学习反馈", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M3-5": ("离线学习试点与冻结版本", [], "技术验收通过并冻结", "technical_acceptance_freeze_recorded"),
    "M4-1": ("学习闭环最小集成", [], "技术验收通过并冻结", "technical_acceptance_freeze_recorded"),
    "M4-2": ("多轮学习反馈与计划调整试点", [], "技术验收通过并冻结", "technical_acceptance_freeze_recorded"),
    "M4-3": ("内部集成与交付准备核对", [], "独立复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-4": ("覆盖与权利登记", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-5": ("来源与版本核对", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-6": ("T1-L1 有限内部草稿与虚构学习样例", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-7": ("T1-L1 专家审阅准备", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-8": ("T2-L1 有限内部草稿与汉传审阅准备", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-9": ("T3-L1 有限内部草稿与藏传审阅准备", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-10": ("T4-L1/L2 跨传统有限内部草稿与审阅准备", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-11": ("36 槽模型评测准备与调用账本", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-12": ("小规模用户试用与真实评测准备", [], "技术复验通过，建议技术冻结，待用户决定", "technical_review_recommendation_only"),
    "M4-13": ("批次收尾与独立复验候选（M4-13）", [], "作者草稿自测；DSH 已按工作区参数复跑；用户随后转交上一候选的独立技术复验通过；未据此正式冻结", "technical_review_and_rerun_reported_passed_not_formally_frozen"),
}

# The closeout candidate directly consumes these upstream packages; this
# audit edge is stated here, not back-written to the historical ledger.
M4_13_DEPS = ["M4-4", "M4-6", "M4-7", "M4-8", "M4-9", "M4-10", "M4-11", "M4-12"]
LEGACY_ID = {"M1": "M1", "M2": "M2-1", "M3": "M3-1"}
for _wid, _dirname, _zname in PACKAGES:
    LEGACY_ID[_wid] = _wid
    LEGACY_ID[_dirname] = _wid


def build_version_ledger(workspace):
    ws = Path(workspace).resolve()
    old = read_json(ws / "chengfo-v05-m4-13/data/version-ledger.json")
    historical_deps = {}
    for entry in old["packages"]:
        wid = LEGACY_ID.get(entry["work_package"], entry["work_package"])
        historical_deps[wid] = [LEGACY_ID.get(d, d) for d in entry.get("depends_on_direct", [])]
    rows = []
    for index, (wid, dirname, zname) in enumerate(PACKAGES, 1):
        title, _unused, evidence, disposition = META[wid]
        direct_deps = M4_13_DEPS if wid == "M4-13" else historical_deps.get(wid, [])
        src = ws / dirname
        zp = ws / zname
        if not src.is_dir() or not zp.is_file():
            raise FileNotFoundError(f"required package missing: {dirname} / {zname}")
        tree = tree_snapshot(src)
        arc = archive_snapshot(zp)
        rows.append({
            "order": index, "work_package": wid,
            "package_id": dirname, "title": title,
            "source_dir": dirname,
            "source_tree": {k: tree[k] for k in ("tree_sha256", "file_count", "bytes")},
            "zip_path": zname, "zip": {
                k: arc[k] for k in ("zip_bytes", "zip_sha256", "zip_member_count",
                                    "zip_file_member_count", "zip_directory_member_count",
                                    "zip_crc_ok", "zip_duplicate_names")
            },
            "historical_depends_on_direct_legacy_ids": [entry.get("depends_on_direct", []) for entry in old["packages"] if LEGACY_ID.get(entry["work_package"], entry["work_package"]) == wid][0] if wid != "M4-13" else [],
            "direct_depends_on": direct_deps,
            "basis": "read-only snapshot taken from the supplied workspace during this candidate build",
            "historical_technical_review_evidence": evidence,
            "current_disposition": disposition,
            "new_freeze_or_acceptance_granted_by_this_candidate": False,
        })
    return {
        "schema_version": "chengfo-v05-closeout-version-ledger-v0.1",
        "generated_date": DATE, "status": "candidate_read_only_recomputed",
        "review_status": "prior_batch_candidate_review_passed_user_reported_not_new_candidate_acceptance",
        "package_count": len(rows),
        "legacy_umbrella_note": "M2-1 maps to historical directory chengfo-v05-m2 and archive chengfo-v05-m2-1.zip; M3-1 maps to chengfo-v05-m3 and chengfo-v05-m3-1.zip. Alternative archives such as the reviewed M4-9 ZIP and m4-3-collab are not the selected canonical baseline.",
        "freeze_inference_policy": "Historical wording is quoted, not promoted. Only M3-5, M4-1 and M4-2 have explicit technical-acceptance-and-freeze wording here; M1 is retained as the historical V0.4 minimal-pilot baseline. M4-13 is not formally frozen.",
        "rows": rows,
        "counts": {"total": len(rows), "explicit_technical_acceptance_freeze_wording": 3,
                   "historical_v04_minimal_pilot_baseline": 1,
                   "not_formally_frozen_user_decision_pending": 1},
    }


def build_dependency_graph(ledger):
    nodes = {r["work_package"] for r in ledger["rows"]}
    edges, missing = [], []
    for r in ledger["rows"]:
        for dep in r["direct_depends_on"]:
            if dep in nodes:
                edges.append({"from": dep, "to": r["work_package"], "meaning": "predecessor precedes dependent"})
            else:
                missing.append([r["work_package"], dep])
    preds = {}
    # Iterate in canonical package order. Iterating the set directly changes
    # JSON key order with PYTHONHASHSEED, producing different archive hashes
    # for identical evidence.
    for w in sorted(nodes):
        reachable, todo = set(), list(next(r["direct_depends_on"] for r in ledger["rows"] if r["work_package"] == w))
        while todo:
            d = todo.pop()
            if d not in reachable and d != w:
                reachable.add(d)
                todo.extend(next((r["direct_depends_on"] for r in ledger["rows"] if r["work_package"] == d), []))
        preds[w] = sorted(reachable)
    return {
        "schema_version": "chengfo-v05-closeout-dependency-graph-v0.1",
        "generated_date": DATE, "status": "expanded_audit_view_not_upstream_rewrite",
        "basis": "M1 through M4-12 direct edges are read from the supplied M4-13 version-ledger (legacy M2/M3 mapped to M2-1/M3-1); the candidate's own M4-13 direct input edge is added for this audit and not back-written. Upstream manifests are unchanged; these edges are not a new GPT certification of dependency completeness.",
        "nodes": sorted(nodes), "edges": edges, "missing_references": missing,
        "transitive_predecessors": preds, "no_missing_reference": not missing,
        "acyclic": not any(n in preds[n] for n in nodes),
        "m4_13_direct_inputs_in_candidate": M4_13_DEPS,
    }


def build_readonly_baseline(workspace, ledger=None):
    ws = Path(workspace).resolve()
    ledger = ledger or build_version_ledger(ws)
    rows = []
    for row in ledger["rows"]:
        rows.append({"work_package": row["work_package"], "kind": "source_tree",
                     "path": row["source_dir"], "bytes": row["source_tree"]["bytes"],
                     "sha256": row["source_tree"]["tree_sha256"], **row["source_tree"]})
        rows.append({"work_package": row["work_package"], "kind": "archive",
                     "path": row["zip_path"], "bytes": row["zip"]["zip_bytes"],
                     "sha256": row["zip"]["zip_sha256"], **row["zip"]})
    controls = ["chengfo-v05-batch-closeout.md"]
    for p in sorted((ws / "chengfo-v05-m4-13").rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo"):
            controls.append(p.relative_to(ws).as_posix())
    for rel in sorted(set(controls)):
        p = ws / rel
        if p.is_file():
            rows.append({"work_package": "M4-13-handoff" if rel.endswith(".md") else "M4-13",
                         "kind": "historical_control_file", "path": rel,
                         "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    rows.sort(key=lambda r: (r["work_package"], r["kind"], r["path"]))
    canonical = "".join(f"{r['path']}\t{r['sha256']}\n" for r in rows)
    return {
        "schema_version": "chengfo-v05-closeout-readonly-baseline-v0.1",
        "generated_date": DATE, "status": "pre_build_read_only_reference",
        "scope": "All 22 upstream source trees and canonical ZIPs, the M4-13 workspace, plus the supplied execution plan. This candidate's directory and final archive are excluded.",
        "row_count": len(rows), "baseline_sha256": sha256_bytes(canonical.encode("utf-8")),
        "rows": rows,
        "note": "A matching recheck is byte-level evidence for these included files only; it is not an external immutable timestamp or proof about excluded files.",
    }


def verify_baseline(workspace, baseline):
    ws = Path(workspace).resolve()
    changes = []
    for r in baseline["rows"]:
        p = ws / r["path"]
        if r["kind"] == "source_tree":
            if not p.is_dir():
                changes.append({"path": r["path"], "issue": "missing_directory"})
                continue
            now = tree_snapshot(p)
            for k in ("tree_sha256", "file_count", "bytes"):
                if now[k] != r[k]:
                    changes.append({"path": r["path"], "issue": "snapshot_mismatch", "field": k, "expected": r[k], "observed": now[k]})
        else:
            if not p.is_file():
                changes.append({"path": r["path"], "issue": "missing_file", "expected_sha256": r["sha256"]})
            else:
                now = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
                for k in ("bytes", "sha256"):
                    if now[k] != r[k]:
                        changes.append({"path": r["path"], "issue": "snapshot_mismatch", "field": k, "expected": r[k], "observed": now[k]})
    return {
        "schema_version": "chengfo-v05-closeout-baseline-recheck-v0.1",
        "checked_date": DATE, "status": "unchanged" if not changes else "changed",
        "ok": not changes, "row_count": len(baseline["rows"]),
        "expected_baseline_sha256": baseline["baseline_sha256"],
        "changes": changes,
        "scope_limit": "Compares only the files enumerated in the candidate baseline; original ZIPs are hashed in place and were never extracted over.",
    }


def build_coverage_matrix(workspace):
    cov = coverage_facts(workspace)
    rows = []
    for mid in ALL_MODULES:
        r = dict(cov["rows"][mid])
        course = cov["courses"].get(mid)
        r.update({
            "minutes_verified_by_teaching": False,
            "evidence_bound_objective_count": None,
            "acceptance_status": "not_accepted",
            "missing_or_blocker": "未形成可发布课程；需补源、补写、清权并获真专家审阅" if course is None else "仅有作者侧有限内部草稿；未获真专家签署、清权或真实学习证据，不得对外",
        })
        rows.append(r)
    return {
        "schema_version": "chengfo-v05-closeout-coverage-matrix-v0.1",
        "generated_date": DATE, "status": "candidate_not_acceptance",
        "counts": cov["counts"], "rows": rows, "draft_sources": cov["courses"],
        "interpretation": "六个课程单元的二十五个作者列出目标来自不同结构，未做语义等值或达标率归一；有限内部草稿数不是完成率，0 个模块通过验收。",
        "source_rule": "Draft detection requires both M4-4 registry course_status=pilot and an actual course file; blocked_source rows contribute no draft or objectives.",
    }


def build_evidence_index(workspace):
    ws = Path(workspace).resolve()
    entries = []
    def add(key, path, role, status="input_evidence", parsed=None):
        p = ws / path
        if not p.is_file():
            raise FileNotFoundError(f"evidence input missing: {path}")
        entries.append({"evidence_key": key, "path": path, "role": role,
                        "status": status, "bytes": p.stat().st_size,
                        "sha256": sha256_file(p), "parsed_fields": parsed or [],
                        "supports": "read-only recomputation only; absence of a field is not proof about the world beyond the record"})
    plan = "chengfo-v05-batch-closeout.md"
    if (ws / plan).is_file():
        add("PLAN", plan, "supplied closeout plan", "task_instruction")
    completion_task = "chengfo-v05-project-completion-task.md"
    if (ws / completion_task).is_file():
        add("TASK-INTEGRATION", completion_task,
            "user-supplied completion task governing this integrated candidate", "task_instruction")
    add("REG", "chengfo-v05-m4-4/data/source-rights-registry.json", "modules, source rights, open requests", parsed=["modules", "sources", "requests"])
    add("C-T1", "chengfo-v05-m4-6/data/course.json", "T1-L1 draft units and objectives", parsed=["lessons", "objectives"])
    add("LEARN-FICT", "chengfo-v05-m4-6/data/learning-evidence.json", "fictional learning examples", parsed=["is_fictional", "real_learning_evidence_records"])
    add("REVIEW-T1", "chengfo-v05-m4-7/data/review-dossiers.json", "Theravada review questions and author-side items", parsed=["counts", "dossiers"])
    add("C-T2", "chengfo-v05-m4-8/data/course.json", "T2-L1 draft units and objectives", parsed=["lessons", "objectives"])
    add("REVIEW-T2", "chengfo-v05-m4-8/data/expert-review-dossier.json", "Han review questions and material bindings", parsed=["counts", "dossiers"])
    add("C-T3", "chengfo-v05-m4-9/data/course.json", "T3-L1 draft unit and objectives", parsed=["learning_outcomes"])
    add("REVIEW-T3", "chengfo-v05-m4-9/data/expert-review-dossier.json", "Tibetan review questions and version binding", parsed=["questions", "binding"])
    add("RIGHTS-T3", "chengfo-v05-m4-9/data/rights-observations.json", "rights observation counts, not clearance", parsed=["counts"])
    add("C-T4L1", "chengfo-v05-m4-10/data/course-T4-L1.json", "T4-L1 cross-tradition draft", parsed=["learning_outcomes"])
    add("C-T4L2", "chengfo-v05-m4-10/data/course-T4-L2.json", "T4-L2 cross-tradition draft", parsed=["learning_outcomes"])
    add("REVIEW-T4", "chengfo-v05-m4-10/data/expert-review-dossier.json", "cross-tradition review questions and roles", parsed=["questions", "vacant_roles", "real_expert_signatures"])
    add("RIGHTS-T4", "chengfo-v05-m4-10/data/rights-authorizations.json", "recorded real authorization count", parsed=["real_authorization_records"])
    add("GOALS-T4", "chengfo-v05-m4-10/data/goals-verification.json", "recorded expert/rights/learning zero fields", parsed=["real_expert_signatures", "real_authorizations", "real_learning_data_records"])
    add("MODEL-LEDGER", "chengfo-v05-m4-11/records/model-call-ledger.json", "36 planned model slots", parsed=["counts", "records"])
    add("MODEL-QA", "chengfo-v05-m4-11/data/qa-test-set.json", "authored evaluation items; no responses", parsed=["items", "counts"])
    add("TRIAL", "chengfo-v05-m4-12/data/trial-protocol.json", "protocol, authorization and zero actual counts", parsed=["activation", "actual_counts"])
    add("TRIAL-SIM", "chengfo-v05-m4-12/results/workflow-simulation.json", "synthetic workflow rehearsal only", parsed=["all_expectations_met", "simulation"])
    add("OLD-LEDGER", "chengfo-v05-m4-13/data/version-ledger.json", "historical 21-package metadata, now remeasured", parsed=["packages"])
    add("OLD-ACCEPT", "chengfo-v05-m4-13/data/acceptance-matrix.json", "prior author-side acceptance, not independent certification", parsed=["items", "overall"])
    add("OLD-ACCEPT-RECHECK", "chengfo-v05-m4-13/results/acceptance-recheck.json", "prior author-side acceptance rerun, not independent certification", parsed=["ok", "decision"])
    return {
        "schema_version": "chengfo-v05-closeout-evidence-index-v0.1", "generated_date": DATE,
        "status": "source_pointers_with_rehashed_bytes",
        "indexing_rule": "A row binds a role to an existing file's current SHA-256. A source may contain an absence flag; zero true-world activity is also cross-checked against ledger records and authorization/activation state, within the evidence's limits.",
        "entries": entries,
        "excluded_from_index": ["candidate-generated data/results (they are derived artifacts, not upstream evidence)", "caches and Finder metadata", "unregistered third-party material"],
        "limits": "This is an offline evidence locator for the provided workspace. It does not authenticate authors, certify doctrines, grant rights, recruit people or establish real intervention effects.",
    }


def build_observation_metrics(workspace):
    ws = Path(workspace).resolve()
    cov = coverage_facts(ws)
    model = model_eval_facts(ws)
    real = real_activity_facts(ws)
    reg = read_json(ws / "chengfo-v05-m4-4/data/source-rights-registry.json")
    d7 = read_json(ws / "chengfo-v05-m4-7/data/review-dossiers.json")
    d8 = read_json(ws / "chengfo-v05-m4-8/data/expert-review-dossier.json")
    d9 = read_json(ws / "chengfo-v05-m4-9/data/expert-review-dossier.json")
    d10 = read_json(ws / "chengfo-v05-m4-10/data/expert-review-dossier.json")
    learn = read_json(ws / "chengfo-v05-m4-6/data/learning-evidence.json")
    rights3 = read_json(ws / "chengfo-v05-m4-9/data/rights-observations.json")
    ledger = read_json(ws / "chengfo-v05-m4-11/records/model-call-ledger.json")
    records = ledger["records"]
    observed_status = dict(Counter(r.get("call_status") for r in records))
    model_observed = {
        "planned_slots_in_records": len(records), "record_call_statuses": observed_status,
        "responses_present": sum(r.get("candidate_response") is not None for r in records),
        "prompt_sent_null_records": sum(r.get("prompt_sent") is None for r in records),
        "raw_responses_present": sum(r.get("raw_response_ref") is not None for r in records),
        "completed_records": observed_status.get("completed", 0),
        "records_with_cost": sum(r.get("total_cost_cny") is not None for r in records),
        "records_with_allow_paid_true": sum(r.get("authorization", {}).get("allow_paid_model_call") is True for r in records),
        "declared_counts": ledger.get("counts", {}),
        "all_records_allow_paid_false": all(r.get("authorization", {}).get("allow_paid_model_call") is False for r in records),
        "all_records_prompt_absent": all(r.get("prompt_sent") is None for r in records),
        "all_records_authorization_not_requested": all(r.get("authorization", {}).get("approval_status") == "not_requested" for r in records),
        "qa_metrics_without_answers": model,
    }
    rights = {
        "registered_sources": len(reg.get("sources", [])),
        "registered_source_status_counts": dict(Counter(s.get("rights_status") for s in reg.get("sources", []))),
        "expansion_use_allowed_true_count": sum(s.get("expansion_use_allowed") is True for s in reg.get("sources", [])),
        "open_registered_requests": sum(r.get("open") is True for r in reg.get("requests", [])),
        "request_status_counts": dict(Counter(r.get("status") for r in reg.get("requests", []))),
        "M4-9_rights_observation_counts": rights3.get("counts", {}),
        "recorded_real_authorizations_m4_10": real.get("m4_10_real_authorizations"),
        "recorded_real_authorization_records_m4_10": len(real.get("m4_10_real_authorization_records") or []),
        "recorded_rights_cleared_sources_m4_10": real.get("m4_10_rights_cleared_sources"),
    }
    expert = {
        "m4_7_dossier_count": len(d7.get("dossiers", [])),
        "m4_7_author_side_items": d7.get("counts", {}),
        "m4_7_declares_real_expert_opinion_signature_authorization_absent": all(x in d7.get("note", "") for x in ("真实专家意见", "签署", "授权")),
        "m4_8_review_counts": d8.get("counts", {}),
        "m4_8_status": d8.get("status"), "m4_8_review_status": d8.get("review_status"),
        "m4_9_real_expert_signatures": d9.get("real_expert_signatures"),
        "m4_10_real_expert_signatures": d10.get("real_expert_signatures"),
        "m4_10_real_appointments": d10.get("real_appointments"),
        "m4_10_real_signed_reviewers": d10.get("real_signed_reviewers"),
        "m4_10_real_expert_review_state": d10.get("real_expert_review_state"),
        "recorded_real_expert_signatures_total_conservative": sum(x for x in [d9.get("real_expert_signatures", 0), d10.get("real_expert_signatures", 0)] if isinstance(x, int)),
    }
    activity = dict(real)
    activity.update({
        "trial_actual_count_categories": len(real.get("trial_actual_counts", {})),
        "trial_actual_count_total": sum(v for v in real.get("trial_actual_counts", {}).values() if isinstance(v, int)),
        "m4_6_real_learning_evidence_records": learn.get("real_learning_evidence_records"),
        "m4_6_fictional_submissions": learn.get("fictional_submissions"),
        "m4_6_fictional_assessments": learn.get("fictional_assessments"),
        "m4_6_is_fictional": learn.get("is_fictional"),
    })
    counts = {
        "work_packages_total": 22, "upstream_preexisting_m4_13_status": "technical_review_and_rerun_reported_passed_not_formally_frozen",
        "modules_total": 12, "limited_internal_draft_modules": cov["counts"]["modules_with_limited_internal_drafts"],
        "blocked_source_modules": cov["counts"]["modules_blocked_source"], "modules_accepted_complete": cov["counts"]["modules_accepted_complete"],
        "draft_course_units": cov["counts"]["draft_course_units"],
        "author_listed_objectives_not_normalized": cov["counts"]["author_listed_objectives_not_cross_package_normalized"],
        "model_slots": len(records), "model_slots_not_run": observed_status.get("not_run", 0),
        "completed_model_runs_in_records": model_observed["completed_records"],
        "paid_model_calls_declared": ledger.get("counts", {}).get("paid_calls_made"),
        "real_model_runs_declared": ledger.get("counts", {}).get("real_model_runs"),
        "real_human_semantic_ratings_declared": ledger.get("counts", {}).get("real_human_annotations"),
        "real_expert_signatures_recorded_conservative": expert["recorded_real_expert_signatures_total_conservative"],
        "real_authorization_records_m4_10": len(real.get("m4_10_real_authorization_records") or []),
        "rights_cleared_sources_m4_10": real.get("m4_10_rights_cleared_sources"),
        "real_user_trial_activity_total": activity["trial_actual_count_total"],
        "real_user_trial_categories_nonzero": sum(v != 0 for v in real.get("trial_actual_counts", {}).values()),
        "real_learning_evidence_records_m4_6": learn.get("real_learning_evidence_records"),
        "release_blocked": True, "v05_complete": False,
    }
    return {
        "schema_version": "chengfo-v05-closeout-observation-metrics-v0.1", "measured_date": DATE,
        "status": "observed_recomputed_from_supplied_records_not_real_world_certification",
        "counts": counts, "coverage": {"counts": cov["counts"], "rows": list(cov["rows"].values())},
        "model_evaluation": model_observed, "real_activity": activity, "rights": rights,
        "expert_review": expert,
        "fictional_or_simulated": {
            "m4_6_is_fictional": True, "fictional_submissions": learn.get("fictional_submissions"),
            "fictional_assessments": learn.get("fictional_assessments"),
            "m4_12_simulation_all_expectations_met": real.get("workflow_sim_expectations_met"),
            "m4_12_simulation_is_synthetic_only": real.get("workflow_sim_is_synthetic_only"),
            "note": "虚构样例和合成流程演练仅检验作者侧流程，不计入真实用户、模型、人工评分、权利或专家证据。",
        },
        "limits": "这些是所交记录中可复算的观测值。0 为该工作区账本的记录数，不证明工作区之外绝无活动；任何真实调用、招募、授权或签署仍须独立原始凭证。",
    }
