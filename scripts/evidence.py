#!/usr/bin/env python3
"""Read-only recomputation helpers over the registered upstream evidence."""
from __future__ import annotations

import json
from pathlib import Path

from common import read_json

COURSE_SPECS = [
    {
        "module_id": "T1-L1", "owner": "chengfo-v05-m4-6", "path": "data/course.json",
        "kind": "lessons", "minutes_key": None, "time_basis": "两份课时均只记 suggested_periods=1，未给出可实证的分钟数。"
    },
    {
        "module_id": "T2-L1", "owner": "chengfo-v05-m4-8", "path": "data/course.json",
        "kind": "lessons", "minutes_key": None, "time_basis": "单课只记 suggested_periods=2，未给出可实证的分钟数。"
    },
    {
        "module_id": "T3-L1", "owner": "chengfo-v05-m4-9", "path": "data/course.json",
        "kind": "single", "minutes_key": "estimated_minutes", "time_basis": "课程稿建议时长，未获真实教学校准。"
    },
    {
        "module_id": "T4-L1", "owner": "chengfo-v05-m4-10", "path": "data/course-T4-L1.json",
        "kind": "single", "minutes_key": "duration_minutes", "time_basis": "课程稿建议时长，未获真实教学校准。"
    },
    {
        "module_id": "T4-L2", "owner": "chengfo-v05-m4-10", "path": "data/course-T4-L2.json",
        "kind": "single", "minutes_key": "duration_minutes", "time_basis": "课程稿建议时长，未获真实教学校准。"
    },
]

ALL_MODULES = [
    "T1-L1", "T1-L2", "T1-L3", "T2-L1", "T2-L2", "T2-L3",
    "T3-L1", "T3-L2", "T3-L3", "T4-L1", "T4-L2", "T4-L3",
]


def paths(workspace):
    ws = Path(workspace).resolve()
    return ws, ws / "chengfo-v05-m4-13"


def upstream_course_counts(workspace):
    """Count lesson/unit and listed-objective entries from actual course JSON."""
    ws = Path(workspace).resolve()
    out = {}
    for spec in COURSE_SPECS:
        p = ws / spec["owner"] / spec["path"]
        doc = read_json(p)
        if spec["kind"] == "lessons":
            units = doc.get("lessons", [])
            objective_count = sum(len(u.get("objectives", [])) for u in units)
            minutes = None
            unit_labels = [u.get("lesson_id") for u in units]
        else:
            units = [doc]
            objective_count = len(doc.get("learning_outcomes") or doc.get("objectives") or [])
            minutes = doc.get(spec["minutes_key"]) if spec["minutes_key"] else None
            unit_labels = [doc.get("course_id")]
        out[spec["module_id"]] = {
            "owner": spec["owner"],
            "source_ref": f"{spec['owner']}/{spec['path']}",
            "source_status": doc.get("status"),
            "source_review_status": doc.get("review_status"),
            "draft_unit_count": len(units),
            "unit_labels": unit_labels,
            "author_listed_objectives": objective_count,
            "estimated_minutes": minutes,
            "time_basis": spec["time_basis"],
        }
    return out


def coverage_facts(workspace):
    """Recompute the 12-module matrix from M4-4 status plus actual course files."""
    ws = Path(workspace).resolve()
    registry = read_json(ws / "chengfo-v05-m4-4/data/source-rights-registry.json")
    courses = upstream_course_counts(ws)
    rows = {}
    for module in registry["modules"]:
        mid = module["module_id"]
        registry_status = module["course_status"]
        course = courses.get(mid)
        draft = registry_status == "pilot" and course is not None
        rows[mid] = {
            "module_id": mid,
            "track": module["track"],
            "level": module["level"],
            "registry_course_status_at_m4_4": registry_status,
            "deliverable_state": "limited_internal_draft_not_for_learners" if draft else "blocked_source_no_course_draft",
            "latest_course_or_design_owner": course["owner"] if draft else None,
            "draft_unit_count": course["draft_unit_count"] if draft else 0,
            "author_listed_objectives": course["author_listed_objectives"] if draft else None,
            "estimated_minutes": course["estimated_minutes"] if draft else None,
        }
    counts = {
        "modules_total": len(rows),
        "modules_with_limited_internal_drafts": sum(r["draft_unit_count"] > 0 for r in rows.values()),
        "modules_blocked_source": sum(r["registry_course_status_at_m4_4"] == "blocked_source" for r in rows.values()),
        "modules_accepted_complete": 0,
        "draft_course_units": sum(r["draft_unit_count"] for r in rows.values()),
        "author_listed_objectives_not_cross_package_normalized": sum((r["author_listed_objectives"] or 0) for r in rows.values()),
    }
    return {"rows": rows, "counts": counts, "courses": courses}


def model_eval_facts(workspace):
    ws = Path(workspace).resolve()
    ledger = read_json(ws / "chengfo-v05-m4-11/records/model-call-ledger.json")
    records = ledger.get("records", [])
    statuses = {}
    for r in records:
        status = r.get("call_status")
        statuses[status] = statuses.get(status, 0) + 1
    qa = read_json(ws / "chengfo-v05-m4-11/data/qa-test-set.json")
    return {
        "planned_slots_in_records": len(records),
        "record_call_statuses": statuses,
        "not_run_in_records": statuses.get("not_run", 0),
        "completed_in_records": statuses.get("completed", 0),
        "failed_in_records": statuses.get("failed", 0),
        "declared_counts": ledger.get("counts", {}),
        "authorization_state": ledger.get("authorization_state"),
        "all_records_authorization_allow_paid_false": all(
            r.get("authorization", {}).get("allow_paid_model_call") is False for r in records
        ),
        "all_records_prompt_absent": all(r.get("prompt_sent") is None for r in records),
        "all_records_have_no_response_ref": all(r.get("raw_response_ref") is None for r in records),
        "all_records_candidate_response_none": all(r.get("candidate_response") is None for r in records),
        "qa_items": len(qa.get("items", [])),
        "qa_counts": qa.get("counts", {}),
    }


def real_activity_facts(workspace):
    ws = Path(workspace).resolve()
    trial = read_json(ws / "chengfo-v05-m4-12/data/trial-protocol.json")
    sim = read_json(ws / "chengfo-v05-m4-12/results/workflow-simulation.json")
    goals10 = read_json(ws / "chengfo-v05-m4-10/data/goals-verification.json")
    rights10 = read_json(ws / "chengfo-v05-m4-10/data/rights-authorizations.json")
    registry = read_json(ws / "chengfo-v05-m4-4/data/source-rights-registry.json")
    actual = trial.get("actual_counts", {})
    return {
        "trial_actual_counts": actual,
        "all_real_activity_counts_zero": bool(actual) and all(v == 0 for v in actual.values()),
        "trial_activation": trial.get("activation", {}),
        "workflow_sim_expectations_met": sim.get("all_expectations_met") is True,
        "workflow_sim_is_synthetic_only": isinstance(sim.get("simulation"), dict) and sim.get("is_fictional") is not False,
        "workflow_sim_not_real_trial_evidence": True,
        "m4_10_real_expert_signatures": goals10.get("real_expert_signatures"),
        "m4_10_real_authorizations": goals10.get("real_authorizations"),
        "m4_10_rights_cleared_sources": goals10.get("rights_cleared_sources"),
        "m4_10_real_learning_data_records": goals10.get("real_learning_data_records"),
        "m4_10_real_authorization_records": rights10.get("real_authorization_records"),
        "m4_4_registered_sources": len(registry.get("sources", [])),
        "m4_4_registered_requests": len(registry.get("requests", [])),
        "m4_4_registered_modules": len(registry.get("modules", [])),
    }


def evidence_metrics(workspace):
    """All raw-derived metrics used by validation and acceptance recomputation."""
    ws = Path(workspace).resolve()
    cov = coverage_facts(ws)
    model = model_eval_facts(ws)
    real = real_activity_facts(ws)
    return {
        "coverage": cov["counts"],
        "coverage_rows": cov["rows"],
        "upstream_course_counts": cov["courses"],
        "model_evaluation": model,
        "real_activity": real,
    }
