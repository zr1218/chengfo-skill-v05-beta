#!/usr/bin/env python3
"""Integrated project truth, evidence requests, rights dockets and decisions.

This module is deliberately offline. It reads only the supplied workspace,
normalizes existing evidence into one inspectable view, and never marks an
external gate satisfied because a template exists.
"""
from __future__ import annotations

import json
from pathlib import Path

from common import read_json, sha256_file
from evidence import ALL_MODULES, coverage_facts, model_eval_facts, real_activity_facts
from metadata import DATE


SCHEMA = "chengfo-v05-completion-candidate-v0.4"
ARCHIVE_NAME = "chengfo-v05-local-completion-candidate.zip"
BATCH_NAME = "chengfo-v05-batch-closeout.zip"


def _read(path):
    return read_json(Path(path))


def _course_meta(path):
    return {"source_file": path.name, "sha256": sha256_file(path)}


def _ref_ids(refs):
    evidence, sources = set(), set()
    for ref in refs or []:
        if isinstance(ref, str):
            evidence.add(ref)
        elif isinstance(ref, dict):
            value = ref.get("evidence_id")
            if value:
                evidence.add(value)
            value = ref.get("source_id")
            if value:
                sources.add(value)
    return sorted(evidence), sorted(sources)


def _draft_module(workspace, module_id):
    """Return a factual course sheet without inventing outcome/evidence links."""
    ws = Path(workspace)
    if module_id == "T1-L1":
        rel = Path("chengfo-v05-m4-6/data/course.json")
        p = ws / rel
        d = _read(p)
        units = []
        for lesson in d["lessons"]:
            refs = [r for o in lesson["objectives"] for r in o.get("evidence_refs", [])]
            eids, sids = _ref_ids(refs)
            objectives = []
            for o in lesson["objectives"]:
                e, s = _ref_ids(o.get("evidence_refs", []))
                objectives.append({"objective_id": o["objective_id"], "statement": o["statement"],
                                   "evidence_ids": e, "source_ids": s,
                                   "source_mapping_status": o.get("status")})
            units.append({"unit_id": lesson["lesson_id"], "title": lesson["title"],
                          "status": lesson["status"], "review_status": lesson["review_status"],
                          "objectives": objectives, "evidence_ids": eids, "source_ids": sids,
                          "assessment_fields_present": sorted(k for k in ("learning_tasks", "life_reflections")
                                                               if lesson.get(k))})
        return {"course": {**_course_meta(p), "relative_path": rel.as_posix(), "title": d["title"],
                           "declared_status": d["status"], "declared_review_status": d["review_status"],
                           "units": units},
                "assessment_boundary": "作者侧学习任务/反思活动存在；真实人工评分与效度校准为 0。",
                "mapping_boundary": "证据引用保留到作者列出的 objective 粒度；未统一为达标率，也未获专家确认。"}
    if module_id == "T2-L1":
        rel = Path("chengfo-v05-m4-8/data/course.json")
        p = ws / rel
        d = _read(p)
        units = []
        for lesson in d["lessons"]:
            refs = [r for o in lesson["objectives"] for r in o.get("evidence_refs", [])]
            eids, sids = _ref_ids(refs)
            objectives = []
            for o in lesson["objectives"]:
                e, s = _ref_ids(o.get("evidence_refs", []))
                objectives.append({"objective_id": o["objective_id"], "statement": o["statement"],
                                   "evidence_ids": e, "source_ids": s,
                                   "source_mapping_status": o.get("status")})
            units.append({"unit_id": lesson["lesson_id"], "title": lesson["title"],
                          "status": lesson["status"], "review_status": lesson["review_status"],
                          "objectives": objectives, "evidence_ids": eids, "source_ids": sids,
                          "assessment_fields_present": sorted(k for k in ("exercises", "rubrics") if lesson.get(k))})
        return {"course": {**_course_meta(p), "relative_path": rel.as_posix(), "title": d["title"],
                           "declared_status": d["status"], "declared_review_status": d["review_status"],
                           "units": units},
                "assessment_boundary": "作者侧练习与量规草案存在；没有真实评分、实测难度或专家效度确认。",
                "mapping_boundary": "保留作者列出的 3 个目标及各自引用；不得把作者映射解释为佛学专家认可。"}
    if module_id == "T3-L1":
        rel = Path("chengfo-v05-m4-9/data/course.json")
        p = ws / rel
        d = _read(p)
        eids, _ = _ref_ids([r for o in d["objectives"] for r in o.get("evidence_refs", [])])
        objectives = [{"objective_id": o["objective_id"], "statement": o["statement"],
                       "evidence_ids": sorted(o.get("evidence_refs", [])),
                       "source_ids": [], "source_mapping_status": "author_listed_evidence_refs_not_expert_approved"}
                      for o in d["objectives"]]
        units = [{"unit_id": d["course_id"], "title": d["title"], "status": d["status"],
                  "review_status": d["review_status"], "estimated_minutes": d["estimated_minutes"],
                  "objectives": objectives, "evidence_ids": eids,
                  "source_ids": sorted(d.get("source_ids", [])),
                  "assessment_fields_present": ["separate assessment.json" if (ws / "chengfo-v05-m4-9/data/assessment.json").is_file() else ""]}]
        return {"course": {**_course_meta(p), "relative_path": rel.as_posix(), "title": d["title"],
                           "declared_status": d["status"], "declared_review_status": d["review_status"],
                           "units": units},
                "assessment_boundary": "独立评分草案存在；作者合成样例不属于真实学习数据，人工校准未完成。",
                "mapping_boundary": "目标到 section/assessment/evidence 的作者映射可见于 M4-9 evidence-map；未获专家确认。"}
    if module_id in ("T4-L1", "T4-L2"):
        rel = Path("chengfo-v05-m4-10/data") / f"course-{module_id}.json"
        p = ws / rel
        d = _read(p)
        catalog = _read(ws / "chengfo-v05-m4-10/data/evidence-catalog.json")
        evidence_rows = next(v for v in catalog.values() if isinstance(v, list) and v and isinstance(v[0], dict)
                             and "evidence_id" in v[0])
        objectives = [{"objective_id": o["id"], "statement": o["statement"], "evidence_ids": [],
                       "source_ids": [], "source_mapping_status": "outcome_level_evidence_mapping_not_defined_in_source"} for o in d["learning_outcomes"]]
        units = [{"unit_id": d["course_id"], "title": d["title"], "status": d["status"],
                  "review_status": d["review_status"], "estimated_minutes": d["duration_minutes"],
                  "objectives": objectives, "evidence_ids": sorted(e["evidence_id"] for e in evidence_rows),
                  "source_ids": sorted({e["source_id"] for e in evidence_rows}),
                  "assessment_fields_present": ["separate assessment file"] if (ws / f"chengfo-v05-m4-10/data/assessment-{module_id}.json").is_file() else []}]
        return {"course": {**_course_meta(p), "relative_path": rel.as_posix(), "title": d["title"],
                           "declared_status": d["status"], "declared_review_status": d["review_status"],
                           "units": units},
                "assessment_boundary": "独立多选题/建构题与量规草案存在；真实语义评分、实测信效度 unpublished/未记录。",
                "mapping_boundary": "原包的 sections 有证据引用，但 learning_outcomes 本身没有逐目标 evidence_refs；本候选不补造该映射。"}
    raise KeyError(module_id)


def _rights_dockets(workspace):
    ws = Path(workspace)
    rows = {}
    def add(source_id, origin, title, status, basis, cleared, modules=None):
        if not source_id:
            return
        row = rows.setdefault(source_id, {"source_id": source_id, "origins": [], "observed_titles": [],
                                          "rights_status_observed": [], "rights_basis_observed": [],
                                          "project_cleared": False, "associated_modules": [],
                                          "required_confirmation": [], "status": "pending_no_verified_project_clearance"})
        if origin not in row["origins"]:
            row["origins"].append(origin)
        if title and title not in row["observed_titles"]:
            row["observed_titles"].append(title)
        if status and status not in row["rights_status_observed"]:
            row["rights_status_observed"].append(status)
        if basis and basis not in row["rights_basis_observed"]:
            row["rights_basis_observed"].append(basis)
        if cleared is True:
            row["project_cleared"] = True
        for m in modules or []:
            if m not in row["associated_modules"]:
                row["associated_modules"].append(m)
    r4 = _read(ws / "chengfo-v05-m4-4/data/source-rights-registry.json")
    for s in r4["sources"]:
        add(s["source_id"], "M4-4", s.get("title"), s.get("rights_status"), s.get("rights_basis_recorded"),
            s.get("rights_cleared", False), s.get("registered_usage_modules") or s.get("associated_module_ids"))
    r5 = _read(ws / "chengfo-v05-m4-5/data/source-registry.json")
    for s in r5["sources"]:
        rr = s.get("rights", {})
        add(s["source_id"], "M4-5", s.get("display_label") or s.get("title_original") or s.get("title"),
            rr.get("copyright_status_observed"), rr.get("note") or rr.get("policy"),
            rr.get("cleared_for_course_body", False), s.get("associated_modules"))
    for n in (8, 9, 10):
        d = _read(ws / f"chengfo-v05-m4-{n}/data/source-registry.json")
        items = next(v for v in d.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "source_id" in v[0])
        for s in items:
            add(s["source_id"], f"M4-{n}", s.get("title") or s.get("label_zh") or s.get("label"),
                s.get("rights_status"), s.get("rights_basis_recorded") or s.get("rights_basis"),
                s.get("rights_cleared", False), s.get("associated_modules") or s.get("registered_usage_modules"))
    for row in rows.values():
        row["origins"].sort()
        row["observed_titles"].sort()
        row["rights_status_observed"].sort()
        row["rights_basis_observed"].sort()
        row["associated_modules"].sort()
        row["required_confirmation"] = [
            "权利人/合格法律审核确认具体文本、译本或注疏的权属与许可依据",
            "明确内部草稿、公开教学、平台发布、商业收费/衍生等适用范围内哪些获批",
            "确认署名、版本/定位、再分发条件、地域/期限/撤回方式并绑定文件哈希",
        ]
        row["recorded_authorization_received"] = False
        row["may_use_template_as_clearance"] = False
    return sorted(rows.values(), key=lambda r: r["source_id"])


EVIDENCE_BLUEPRINTS = {
    "EXT-01": ["具名审阅人的身份、教义/巴利语文学资质范围、利益冲突声明与日期",
               "绑定课程/证据文件哈希的逐条意见；对争议点的修改或批准及签署",
               "对 T1-L1 局限的裁定，以及 T1-L2/L3 补源和课程范围的专家决定"],
    "EXT-02": ["具名汉传审阅人资质、利益冲突声明与日期；绑定实际版本的逐条意见",
               "CBETA/T1712 层位、术语与宗派定位的明确结论，不把古疏等同原典",
               "T2-L2/L3 所需经论/注疏版本与可用范围的专家意见"],
    "EXT-03": ["具名藏文语文学/藏传经疏专家资质、利益冲突声明与日期",
               "对德格/THDL/84000 版本身份、引文粒度、校勘和许可差异的确认",
               "T3-L2/L3 补源和课程边界意见；Toh3821 未阅正文不得冒充已审"],
    "EXT-04": ["跨传统专家对 T4-L1/L2、M4-11 问题与评分锚点的逐项审阅和签署",
               "对教义不可过度等同、层位与错误归属边界的具体裁定",
               "独立教育测量/评分效度意见；与作者映射口径不同的地方保留原文"],
    "EXT-05": ["权利人或合格法律顾问逐来源、逐版本、逐拟用范围的原件意见",
               "许可证原文/权属链、允许与禁止用途、署名/再分发条件和地域期限",
               "针对所有实际证据来源的逐项清权结论；网页声明不自动等于项目授权"],
    "EXT-06": ["用户对模型提供方、确切模型/版本、单次与总额硬上限、数据用途的书面授权",
               "真实调用凭证/平台账单、完整提示词与原始响应、时间、费用、重试和失败记录",
               "36 槽逐槽状态及偏离/取消原因；未获授权保持 not_run，不伪造价格或输出"],
    "EXT-07": ["与作者无利益冲突的具名合格评分员资质、培训和利益冲突声明",
               "盲评原始量表、置信/分歧、仲裁记录、评分者信度与最终裁决",
               "真实人工语义评分/仲裁的版本化原始凭据；机械检查绝不替代语义结论"],
    "EXT-08": ["合格伦理/人研究审查或明确的适用性决定及审批文件",
               "数据保护/隐私/法务意见、知情同意、撤回删除、保留期限与事件响应演练记录",
               "研究方案、补偿、招募材料、数据流与最小化/匿名化措施的批准版本"],
    "EXT-09": ["有资质临床/危机干预专家的审阅意见和适用边界",
               "经核实、可更新且按地区配置的转介资源；不编造热线或诊断",
               "真实分级响应演练/事件复盘、升级路径和负责人；须区分演练与真实事件"],
    "EXT-10": ["目标平台、支付/财务及目标司法辖区合规顾问的书面核验意见",
               "平台规则、宗教信息服务、消费者保护、未成年人、税务与收费的逐项判断",
               "公开/发布/收费范围、声明文本和负责人决定；模板不构成法律意见"],
    "EXT-11": ["用户提交给独立复审者的最终候选 ZIP、SHA-256、manifest 和运行环境",
               "独立复验原件/命令输出、逐项验收结论与缺陷清单；作者自测不能替代",
               "知情用户对正式冻结、发布和收费的决策；未达全部门槛不提交虚假完成声明"],
}


def build_external_registry(workspace, handoffs_data):
    actions = handoffs_data["external-actions.json"]["actions"]
    rows = []
    for a in actions:
        rows.append({"gate_id": a["action_id"], "title": a["title"],
                     "gap_ids": a["gap_ids"], "external_owner_role": a["external_owner_role"],
                     "status": "not_received", "verified_evidence_records": 0,
                     "template_is_evidence": False, "artifact_requirements": EVIDENCE_BLUEPRINTS[a["action_id"]],
                     "receipt_fields": ["received_at", "submitted_by", "original_artifact_path", "sha256",
                                        "signature_or_identity_check", "scope_and_version", "reviewer", "verification_result"],
                     "receiver_and_archive": "用户或获明确书面授权的具名人员接收原件；DSH 仅可核对格式/完整性，不能自签外部事实。",
                     "blocking_effect": "未收到并核验合格原件前，对应外部门槛保持未满足。"})
    return {"schema_version": SCHEMA + "-external-evidence-registry", "generated_date": DATE,
            "status": "instructions_only_no_external_evidence_received",
            "counts": {"gates": len(rows), "satisfied": 0, "not_received": len(rows), "verified_evidence_records": 0},
            "gates": rows,
            "source_docket": "data/external-actions.json", "no_external_action_performed": True}


DECISIONS = [
    ("DEC-01", "专家审阅范围、报酬与联系授权", ["EXT-01", "EXT-02", "EXT-03", "EXT-04"], "用户指定或批准可信机构/具名专家、语言、题量、审阅深度、报酬与附带条件。", "先做小范围付费可行性询价；发送前展示具体人/机构与预算。", "不能由 DSH 猜收件人、承诺宗教权威或替专家签署。"),
    ("DEC-02", "权利清权与法律顾问委托", ["EXT-05"], "确认优先清权来源顺序、目标用途（内部/公开/收费）与法务预算。", "逐来源询价或按小时预算；网页许可观察不作为法律意见。", "未清权来源不得进入公开/商业发行；不能先发布后补票。"),
    ("DEC-03", "真实模型评测提供方、费用硬上限与数据处理", ["EXT-06"], "选择获批模型/版本、授权预算、日志留存边界和停止规则。", "先给 36 槽批次硬上限及分批/止损方案；实际报价以平台账单为准，不编造。", "不输入未清权全文到禁止使用的第三方服务；无授权保持 not_run。"),
    ("DEC-04", "独立人工语义评分员与仲裁", ["EXT-07"], "批准评分员资质、人数、盲法、时薪/总量、分歧仲裁与记录保存。", "用 M4-11 评分规范与问题集估算轮次；真实分数只来自获批真人。", "作者、模型或合成样本不能充真人评分；注意利益冲突与隐私。"),
    ("DEC-05", "伦理/隐私审查和真实用户研究", ["EXT-08", "EXT-09"], "指定审查机构/责任人、目标人群、上限、补偿、危机转介与数据保留。", "取得适用审查/法务意见后再准备招募；先小样本且不收集未批准个人信息。", "未获批准不得招募或收集真实数据；危机场景不得只靠关键词或未经核实的热线。"),
    ("DEC-06", "公开发布、平台收费与最终冻结/验收", ["EXT-10", "EXT-11"], "用户决定是否公开发布、发布位置/平台、收费、免费范围及正式冻结。", "先审合规与验收证据，再决定发布；可继续仅在内部保留 blocked 候选。", "不自行发布、不宣称绝对权威/保证开悟/全藏覆盖；正式冻结和收费由用户作出。"),
]


def build_decision_pack():
    rows = []
    for did, title, gates_covered, decision, preparatory_action, risk in DECISIONS:
        rows.append({"decision_id": did, "title": title, "external_gate_ids": gates_covered,
                     "status": "awaiting_explicit_user_decision", "approval_received": False,
                     "requested_decision": decision, "concrete_next_step_once_approved": preparatory_action,
                     "budget": "未承诺；用户须给出币种、金额/单价上限与停止条件后再询价或执行。",
                     "key_risk_or_constraint": risk,
                     "ready_author_materials": ["data/module-integration-matrix.json", "data/expert-review-dossiers.json",
                                                "data/evidence-index.json", "data/rights-clearance-dockets.json",
                                                "data/external-evidence-registry.json"],
                     "recipient_policy": "发件人、实际收件人与渠道须由用户确认或批准；当前无任何发送或委任。"})
    return {"schema_version": SCHEMA + "-user-decision-pack", "generated_date": DATE,
            "status": "ready_for_user_decisions_not_authorized",
            "counts": {"decisions": len(rows), "approved": 0, "external_sends": 0, "payments": 0, "recruitments": 0},
            "default": {"hold_external_actions": True, "release_decision": "blocked"},
            "decisions": rows}


def build_integrated(workspace, batch_data):
    ws = Path(workspace)
    coverage = coverage_facts(ws)
    obs = batch_data["observation-metrics.json"]
    source_registry = _read(ws / "chengfo-v05-m4-4/data/source-rights-registry.json")
    module_registry = {m["module_id"]: m for m in source_registry["modules"]}
    requests_by_id = {r["request_id"]: r for r in source_registry["requests"]}
    modules = []
    for row in coverage["rows"].values():
        mid = row["module_id"]
        draft = mid in {"T1-L1", "T2-L1", "T3-L1", "T4-L1", "T4-L2"}
        r4 = module_registry[mid]
        module_requests = [requests_by_id[rid] for rid in r4.get("request_ids", [])
                           if rid in requests_by_id]
        # These are the source owner's unresolved requests, not acquired sources.
        # Keep the original locator requirement, status and expert flag verbatim.
        source_context = {
            "has_written_pilot_in_m4_4": r4.get("has_written_pilot"),
            "request_ids": list(r4.get("request_ids", [])),
            "open_requests": module_requests,
            "registered_or_available_source_ids": list(r4.get("registered_or_available_source_ids", [])),
            "candidate_source_ids_not_authorized": list(r4.get("candidate_source_ids", [])),
            "uncovered_framework_objectives": list(r4.get("uncovered_objectives", [])),
            "all_associated_source_ids": list(r4.get("all_associated_source_ids", [])),
        }
        if draft:
            course = _draft_module(ws, mid)
            objective_count = sum(len(u["objectives"]) for u in course["course"]["units"])
            unit_ids = [u["unit_id"] for u in course["course"]["units"]]
            state = row["deliverable_state"]
            blocked_reason = None
            blockers = ["有限内部草案；缺真实专家签署、清权、模型/人工评测与真实学习证据。"]
            if r4.get("uncovered_objectives"):
                blockers.append("框架中尚未被作者课程覆盖的目标：" + "；".join(r4["uncovered_objectives"]) + "。")
        else:
            course = None
            objective_count = 0
            unit_ids = []
            state = row["deliverable_state"]
            request_notes = [
                f"{r['request_id']}（{r['need_type']}；用于{r['needed_for']}）："
                f"{r['required_edition_or_locator']}；M4-4 状态={r['status']}，"
                f"expert_needed={str(r['expert_needed']).lower()}。"
                for r in module_requests
            ]
            blocked_reason = ("尚未形成本模块课程草稿；不得用一般性常识或虚构引文替代。"
                              "M4-4 登记的未关闭来源请求：" + " ".join(request_notes))
            blockers = [blocked_reason, "来源请求关闭不等于项目清权、专家认可或课程验收；需另核原件、范围和真实审阅。"]
        modules.append({
            "module_id": mid, "track": row["track"], "level": row["level"],
            "deliverable_state": state,
            "acceptance_status": "not_accepted", "v05_complete": False,
            "framework_planned_objectives": r4.get("learning_objectives", []),
            "author_drafted_objective_count": objective_count, "draft_unit_ids": unit_ids,
            "course_or_design": course,
            "source_registry_context": source_context,
            "blocked_source_reason": blocked_reason,
            "dimensions": {
                "sources": "limited_internal_source_drafts" if draft else "blocked_source_no_course_draft",
                "course": state,
                "expert_review": "author_preparation_only_no_real_signature_recorded",
                "rights_clearance": "not_cleared_zero_project_authorizations_recorded",
                "model_evaluation": "not_run_zero_real_calls_project_wide",
                "human_semantic_rating": "none_recorded_project_wide",
                "real_user_trial": "not_started_zero_real_activities_project_wide",
                "privacy_safety": "draft_forms_rules_only_no_ethic_or_clinical_approval",
            },
            "blockers": blockers,
        })

    truth = {
        "schema_version": SCHEMA + "-project-truth-table", "generated_date": DATE,
        "status": "single_integrated_author_side_view_not_final_acceptance",
        "overall": {"release_decision": "blocked", "release_authorized": False, "v05_complete": False,
                    "final_acceptance": False, "formal_freeze_granted": False,
                    "m4_14_started": False, "all_scoped_goals_have_sufficient_evidence": False,
                    "material_issues_closed": False},
        "counts": {"work_packages_preserved": len(batch_data["version-ledger.json"]["rows"]),
                   "modules_total": len(modules), "limited_internal_draft_modules": 5,
                   "blocked_source_modules": 7, "modules_accepted_complete": 0,
                   "draft_course_units": sum(len(m["draft_unit_ids"]) for m in modules),
                   "author_listed_course_objectives": sum(m["author_drafted_objective_count"] for m in modules),
                   "blocked_modules": 7,
                   "open_source_requests_in_m4_4": sum(1 for r in source_registry["requests"] if r.get("open") is True),
                   "gaps_open": 11, "gaps_closed": 0,
                   "acceptance_items": 14, "acceptance_items_accepted": 0,
                   "external_gates_satisfied": 0, "real_expert_signatures": 0,
                   "rights_cleared_sources": 0, "real_model_runs": 0, "real_human_semantic_ratings": 0,
                   "real_user_trial_activities": 0},
        "prior_candidate": {
            "path": "../chengfo-v05-batch-closeout", "archive_sha256": "d0adce61dea4d1841358af3b64204d54fb329ab975ad3ae7e42541c6e2252b27",
            "independent_review_received_via_user": True,
            "recorded_outcome": "用户转交独立技术复验通过并同步到 Obsidian；候选状态可更新为技术复验通过、发布仍 blocked。",
            "scope": "仅上一批次候选；不是本集成候选的独立复验，也不等于正式冻结或真实世界门槛通过。"},
        "corrections_log": [
            {"id": "COR-01", "historical_location": "上一批次 version-ledger", "historical": "M4-13 与上一候选标记待独立复验",
             "current": "用户已转交上一候选独立技术复验通过；历史 JSON 不改写，本表记录后续证据。本新候选仍待终检。"},
            {"id": "COR-02", "historical_location": "阶段交接摘要", "historical": "25 个作者列出目标容易被误读成 25 个学习达标",
             "current": "25 仅为 5 个草稿内作者列出课程目标总数；口径未统一，不等同覆盖/达标率；7 个模块无课程草稿。"},
            {"id": "COR-03", "historical_location": "M4-10 learning_outcomes", "historical": "课程 sections 有证据引用",
             "current": "逐条 learning_outcome 没有独立 evidence_refs 字段；不得回填为逐目标已证。本候选保留为空。"},
        ],
        "modules": modules, "external_gates_unmet": 11,
        "authorizations_summary": {"real_user_model_authorization": False, "real_rights_authorization": False,
                                   "real_ethics_approval": False, "publication_or_charging_authorization": False,
                                   "external_send_or_recruit_authorization": False},
    }
    rights = {"schema_version": SCHEMA + "-rights-clearance-dockets", "generated_date": DATE,
              "status": "dockets_only_no_verified_clearance", "counts": {"sources_observed": 0, "cleared": 0},
              "notice": "公有领域/CC/CBETA 或网页可访问的观察均不等于本项目已取得适用范围的授权。", "sources": _rights_dockets(ws)}
    rights["counts"]["sources_observed"] = len(rights["sources"])
    rights["counts"]["cleared"] = sum(1 for r in rights["sources"] if r["project_cleared"] is True)
    external = build_external_registry(ws, batch_data)
    decisions = build_decision_pack()
    trace = build_task_traceability(ws, truth, external)
    return {"project-truth-table.json": truth, "rights-clearance-dockets.json": rights,
            "external-evidence-registry.json": external, "user-decision-pack.json": decisions,
            "task-traceability.json": trace}


def markdown_for_integrated(data):
    truth = data["project-truth-table.json"]
    c = truth["counts"]
    lines = ["# 项目唯一真相表（本候选生成快照）", "",
             "> 作者侧集成视图，不是独立验收证书；旧包与旧证据不改写。", "",
             f"- 结论：`release_decision=blocked`；V0.5 未完成；最终验收/正式冻结未授予。",
             f"- 工作包 {c['work_packages_preserved']} 个；模块 12：有限内部草稿 {c['limited_internal_draft_modules']}、`blocked_source` {c['blocked_source_modules']}、验收完成 {c['modules_accepted_complete']}。",
             f"- 6 个草稿单元、25 个作者列出课程目标（口径未统一，非达标率）；缺口 11 open、外部门槛满足 0。",
             "- 真实专家签署、项目清权授权、真实模型运行/付费调用、真实人工语义评分、真实用户活动均为 0。", "",
             "## 12 模块逐项状态", "",
             "| 模块 | 交付状态 | 单元/作者目标 | 来源/课程 | 专家·权利·模型·人工·真实试用·治理 |",
             "|---|---|---:|---|---|"]
    for m in truth["modules"]:
        dim = m["dimensions"]
        lines.append(f"| {m['module_id']} | `{m['deliverable_state']}` | {len(m['draft_unit_ids'])}/{m['author_drafted_objective_count']} | {dim['sources']}；{dim['course']} | 均未通过（专家准备、未清权、模型 not_run、无人工评分、未试用、无治理审批） |")
    lines += ["", "## 7 个 blocked_source 的具体来源请求", "",
              "> 证据来自 M4-4 原始来源权利登记。它们是**未关闭的请求/候选线索**，不是已取得、已核实或已清权的来源。具体原件、范围与专家意见未收到前不编写课程。", "",
              "| 模块 | 未关闭请求 | 候选/已登记来源 ID（仅线索） | 尚需提交或核实的内容 |",
              "|---|---|---|---|"]
    for m in truth["modules"]:
        if not m["blocked_source_reason"]:
            continue
        ctx = m["source_registry_context"]
        reqs = ctx["open_requests"]
        req_bits = "<br>".join(
            f"{r['request_id']} · {r['need_type']}（{r['needed_for']}）" for r in reqs
        )
        need_bits = "<br>".join(
            f"{r['request_id']}：{r['required_edition_or_locator']}；{r['status']}；需专家={r['expert_needed']}"
            for r in reqs
        )
        seeds = ", ".join(ctx["candidate_source_ids_not_authorized"] or ctx["registered_or_available_source_ids"]) or "未登记候选"
        lines.append(f"| {m['module_id']} | {req_bits} | {seeds} | {need_bits} |")
    lines += ["", f"M4-4 共 {c['open_source_requests_in_m4_4']} 项 open 请求，其中 R8 关联的 T4-L1 已有草稿但来源元数据仍待核；其余 7 项对应上述 7 个 blocked 模块（R3 同时关联 T3-L2 与 T4-L2）。请求未关闭、第三方链接、公有领域标签、作者草稿均不等于项目授权或课程验收。", ""]
    lines += ["", "## 历史更正条目（不改旧证据）", ""]
    for x in truth["corrections_log"]:
        lines.append(f"- **{x['id']}**（`{x['historical_location']}`）：{x['historical']} → {x['current']}")
    lines += ["", "## 机器可读事实", "", "- [完整真相 JSON](../data/project-truth-table.json)",
              "- [模块逐目标/来源事实](../data/module-integration-matrix.json)",
              "- [权利清权台账](../data/rights-clearance-dockets.json)",
              "- [外部门槛与所需原件](../data/external-evidence-registry.json)",
              "- [用户决策包](../data/user-decision-pack.json)", ""]
    decisions = data["user-decision-pack.json"]
    lines += ["# 用户集中决策包（未授权、未发送）", "",
              "> DSH 已完成本地准备；任何对外联系、委托、付费、招募或发布均未发生。费用只能由用户设硬上限；本包不编造报价。", ""]
    for d in decisions["decisions"]:
        lines += [f"## {d['decision_id']} {d['title']}", f"- 状态：`{d['status']}`；关联门槛：{', '.join(d['external_gate_ids'])}。",
                  f"- 请求决定：{d['requested_decision']}", f"- 获批后的具体动作：{d['concrete_next_step_once_approved']}",
                  f"- 预算：{d['budget']}", f"- 风险/边界：{d['key_risk_or_constraint']}", ""]
    rights = data["rights-clearance-dockets.json"]
    lines += ["# 逐来源权利清权工作台账", "",
              f"> 观察 {rights['counts']['sources_observed']} 个规范化来源记录；项目已清权 {rights['counts']['cleared']}。{rights['notice']}", "",
              "| 来源 ID | 原登记包 | 观察标题/标签 | 权利观察 | 项目清权 |", "|---|---|---|---|---|"]
    for s in rights["sources"]:
        title = s["observed_titles"][0] if s["observed_titles"] else "未命名字段"
        status = s["rights_status_observed"][0] if s["rights_status_observed"] else "见原登记"
        lines.append(f"| `{s['source_id']}` | {', '.join(s['origins'])} | {title.replace('|','／')} | {status.replace('|','／')} | 否 |")
    lines += ["", "每个来源的待权利人确认事项、绑定原件的字段和禁止以模板代替授权的规则见 [JSON](../data/rights-clearance-dockets.json)。", ""]
    ext = data["external-evidence-registry.json"]
    lines += ["# 11 项外部证据门槛：责任角色与原件要求", "",
              "> 当前全部未收到。角色是请求对象类别，不代表已找到具体具名人或已联系。", ""]
    for g in ext["gates"]:
        lines += [f"## {g['gate_id']} {g['title']}", f"- 外部责任角色：**{g['external_owner_role']}**；关联缺口：{', '.join(g['gap_ids'])}；状态：`{g['status']}`。",
                  "- 所需原件（收件后核对身份/权限、范围、版本、时间和签名）："]
        lines += [f"  - {x}" for x in g["artifact_requirements"]]
        lines += [f"- 阻塞效果：{g['blocking_effect']}", ""]
    dec_start = lines.index("# 用户集中决策包（未授权、未发送）")
    right_start = lines.index("# 逐来源权利清权工作台账")
    outputs = {"docs/TRUTH-TABLE.md": "\n".join(lines[:dec_start]) + "\n",
            "docs/EXTERNAL-EVIDENCE.md": "\n".join(lines[lines.index("# 11 项外部证据门槛：责任角色与原件要求"):]) + "\n",
            "docs/RIGHTS-CLEARANCE-DOCKETS.md": "\n".join(lines[right_start:lines.index("# 11 项外部证据门槛：责任角色与原件要求")]) + "\n",
            "docs/DECISION-PACK.md": "\n".join(["# 用户集中决策包（未授权、未发送）", ""] + lines[dec_start + 2:right_start]) + "\n"}
    outputs["docs/TASK-TRACEABILITY.md"] = markdown_for_task_traceability(data["task-traceability.json"])
    if "v05-project-truth-table.json" in data:
        # Keep the earlier generated records byte-faithful in substance while
        # making their temporal scope unmistakable to a reader of this bundle.
        banner = "\n> **前版快照，不是当前 V0.5 计数。** 此页保留 0.4 阶段的五草稿/七阻断口径；本轮新增原典与四草稿见 [V0.5 本地深化报告](V05-DEEPENING-REPORT.md) 和 [V0.5 当前机器真相](../data/v05-project-truth-table.json)。\n"
        for rel in ("docs/TRUTH-TABLE.md", "docs/TASK-TRACEABILITY.md"):
            text = outputs[rel]
            first, rest = text.split("\n", 1)
            outputs[rel] = first + "\n" + banner + rest
    return outputs


def build_module_matrix(workspace, batch_data):
    integrated = build_integrated(workspace, batch_data)
    truth = integrated["project-truth-table.json"]
    return {"schema_version": SCHEMA + "-module-integration-matrix", "generated_date": DATE,
            "status": "author_side_local_workbook_not_expert_approved",
            "counts": {"modules": len(truth["modules"]), "with_internal_course_drafts": 5,
                       "blocked_source": 7, "accepted_complete": 0},
            "boundaries": ["框架计划目标不是已编写课程目标。", "作者列出的课程目标引用不是专家批准或达标率。",
                           "T4-L1/L2 的 learning_outcomes 无逐目标 evidence_refs；不从章节引用补造。"],
            "modules": truth["modules"]}


def build_task_traceability(ws, truth, external):
    """Map the supplied user task to honest local artifacts and pending gates.

    A completed local documentation row is NOT evidence that a real-world gate
    passed. Reviews, rights, model runs and trials stay explicitly pending or
    unauthorized; this annex cannot change the release decision.
    """
    ws = Path(ws)
    qa = _read(ws / "chengfo-v05-m4-11/data/qa-test-set.json")
    mech = _read(ws / "chengfo-v05-m4-11/results/mechanical-selftest.json")
    neg = [p for p in mech.get("probes", []) if p.get("expected_issue_codes")]
    assert qa["counts"]["total"] == len(qa["items"]) == 36
    assert len(qa["items"]) == 36 and mech.get("probe_count") == len(mech.get("probes", []))
    assert mech.get("all_expectations_met") is True
    assert mech.get("semantic_scores_produced") == 0 and mech.get("real_model_runs") == 0
    counts = truth["counts"]
    rows = [
        {"id": "T1-01", "task_phase": "1", "requirement": "复核 M1–M4-13 目录、归档、SHA-256、实测状态与依赖",
         "status": "local_artifact_complete",
         "evidence": f"版本账本实测 {counts['work_packages_preserved']} 个既有工作包；依赖图、源树/ZIP 身份、77 行只读重核见生成数据。M4-13 原状态保留为技术复验已报告通过但未正式冻结。",
         "candidate_artifacts": ["data/version-ledger.json", "data/dependency-graph.json", "data/readonly-baseline.json"],
         "source_inputs": [], "external_gates": ["EXT-11"], "remaining": "本候选自身仍需独立终检；不重写旧包身份。"},
        {"id": "T1-02", "task_phase": "1", "requirement": "汇总 12 模块的来源、课程、专家、权利、模型、人工评分、真实试用与治理状态",
         "status": "local_artifact_complete",
         "evidence": f"{counts['modules_total']} 模块×8 类维度；5 个有限内部草稿、7 个 blocked_source、0 个验收完成；36 模型槽继承记录全 not_run，真实活动/审批为 0。",
         "candidate_artifacts": ["data/project-truth-table.json", "data/module-integration-matrix.json", "data/observation-metrics.json"],
         "source_inputs": ["chengfo-v05-m4-4/data/source-rights-registry.json"], "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04", "EXT-05", "EXT-06", "EXT-07", "EXT-08", "EXT-09"],
         "remaining": "状态已登记不等于维度通过；真实外部证据仍缺。"},
        {"id": "T1-03", "task_phase": "1", "requirement": "逐条对应 M4-13 的 14 项验收矩阵与 11 项缺口；不一致另记更正、不覆盖原证据",
         "status": "local_artifact_complete",
         "evidence": f"{counts['acceptance_items']} 验收项、{counts['gaps_open']} 高优先级缺口均保留；3 条更正记录区分 25 目标/达标率、T4 目标层映射及上一批次复验状态。",
         "candidate_artifacts": ["data/acceptance-matrix.json", "data/gap-register.json", "data/project-truth-table.json"],
         "source_inputs": [], "external_gates": ["EXT-11"], "remaining": "映射是待核材料；无验收项因此被判定通过。"},
        {"id": "T1-04", "task_phase": "1", "requirement": "每项外部门槛列责任角色、所需原件、接收日期、复核方法、完成条件",
         "status": "local_artifact_complete",
         "evidence": f"{external['counts']['gates']} 项门槛均未满足；角色、原件、方法、完成条件与未收到状态已登记；不虚构具名被联系人或收件日。",
         "candidate_artifacts": ["data/external-evidence-registry.json", "data/user-decision-pack.json", "docs/EXTERNAL-EVIDENCE.md"],
         "source_inputs": [], "external_gates": [g["gate_id"] for g in external["gates"]], "remaining": "所有外部原件待提交；具体真人需用户知情批准后联系。"},
        {"id": "T2-01", "task_phase": "2", "requirement": "逐模块调查来源候选、版次与定位，并区分现场核验和目录/二手线索",
         "status": "partially_prepared_external_pending",
         "evidence": "保留 M4-4 的 8 项 open 请求、候选 ID、所需版次/段落/权限与 link_only/unverified 状态；候选未被写成现场核验或已获权来源。",
         "candidate_artifacts": ["data/project-truth-table.json", "data/rights-clearance-dockets.json"],
         "source_inputs": ["chengfo-v05-m4-4/data/source-rights-registry.json"], "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04", "EXT-05"],
         "remaining": "新增原件需有权限者/具格专家提交版次页、段落和核对意见；本轮未伪造或新增一手核验声明。"},
        {"id": "T2-02", "task_phase": "2", "requirement": "逐模块完成课程内容、目标、前置、引用、练习和评分草案并逐条映射证据",
         "status": "partially_prepared_external_pending",
         "evidence": "保留 5 个有限内部草稿：6 单元、25 个作者列出目标及作者映射；T4 逐 outcome 证据缺字段，保留空映射；7 个模块无草稿。",
         "candidate_artifacts": ["data/module-integration-matrix.json", "docs/TRUTH-TABLE.md"],
         "source_inputs": ["chengfo-v05-m4-6/data/course.json", "chengfo-v05-m4-8/data/course.json", "chengfo-v05-m4-9/data/course.json", "chengfo-v05-m4-10/data/course-T4-L1.json", "chengfo-v05-m4-10/data/course-T4-L2.json"],
         "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04", "EXT-07"], "remaining": "5 草稿仅内部材料；7 模块 blocked_source，缺专家审定、前提/练习评分效度与授权，不能冒充完整课程。"},
        {"id": "T2-03", "task_phase": "2", "requirement": "资料缺失处明确 blocked_source，不编造经论、译者、版本、段落或教义",
         "status": "local_artifact_complete",
         "evidence": "7 模块逐项绑定 R4/R5/R1/R2/R3+R6/R6/R7 等未关闭请求；T4 草稿的 R8/R3 也保留。25 目标未计达标率；没有新增经论或段落。",
         "candidate_artifacts": ["data/project-truth-table.json", "docs/TRUTH-TABLE.md"],
         "source_inputs": ["chengfo-v05-m4-4/data/source-rights-registry.json"], "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04"],
         "remaining": "防止无依据写作的本地边界已完成；解除 blocked_source 仍要真实来源。"},
        {"id": "T2-04", "task_phase": "2", "requirement": "更新问答评测集、机械验证与失败案例",
         "status": "partially_prepared_external_pending",
         "evidence": f"继承 M4-11：{qa['counts']['total']} 题、六类各 6；{mech['probe_count']} 个合成机械探针期望全满足，其中 {len(neg)} 个含错误举报的负向探针；语义评分/真实模型运行均 0。新增的是本候选的追踪登记，不是新评测题或新模型失败数据。",
         "candidate_artifacts": ["data/task-traceability.json", "data/external-evidence-registry.json"],
         "source_inputs": ["chengfo-v05-m4-11/data/qa-test-set.json", "chengfo-v05-m4-11/results/mechanical-selftest.json"], "external_gates": ["EXT-04", "EXT-06", "EXT-07"],
         "remaining": "题目/探针仍为作者侧草稿；缺专家效度审阅、真实模型原始响应与失败案例、人工盲评/裁决。合成探针不是真实模型失败。"},
        {"id": "T2-05", "task_phase": "2", "requirement": "统一命令入口、依赖路径、干净目录复测说明与测试日志",
         "status": "local_artifact_complete",
         "evidence": "chengfo.py 子命令共享 --workspace；README/REPORT 给出运行方式；包外保留完整入口日志、构建/解压验证与 19 项测试日志，ZIP 可全新解压复测。",
         "candidate_artifacts": ["chengfo.py", "README.md", "docs/REPORT.md", "docs/INDEPENDENT-REVIEW.md"],
         "source_inputs": [], "external_gates": ["EXT-11"], "remaining": "本地复测可核；独立复验/最终冻结仍待 EXT-11。"},
        {"id": "T2-06", "task_phase": "2", "requirement": "隐私数据治理与安全升级流程本地包",
         "status": "partially_prepared_external_pending",
         "evidence": "表单、同意/撤回/删除、危机转介及事件处理材料仅本地准备；真实试用 0、十类活动全 0，无真实个人信息被收集。",
         "candidate_artifacts": ["docs/SCOPE.md", "data/form-checklist.json"],
         "source_inputs": ["chengfo-v05-m4-12/data/trial-protocol.json", "chengfo-v05-m4-12/results/workflow-simulation.json"], "external_gates": ["EXT-08", "EXT-09", "EXT-10"],
         "remaining": "伦理/隐私/法务、临床安全与平台合规均未批准；本地模板不等于审批或专业验证。"},
        {"id": "T2-07", "task_phase": "2", "requirement": "各传统专家审阅包绑定课程/来源版本哈希并说明待答问题与可接受证据",
         "status": "partially_prepared_external_pending",
         "evidence": "已有南传、汉传、藏传与跨传统审阅问题/角色/版本绑定，集成候选纳入并登记真实签署为 0；没有发送。",
         "candidate_artifacts": ["data/expert-review-dossiers.json", "data/external-evidence-registry.json"],
         "source_inputs": ["chengfo-v05-m4-7/data/review-dossiers.json", "chengfo-v05-m4-8/data/expert-review-dossier.json", "chengfo-v05-m4-9/data/expert-review-dossier.json", "chengfo-v05-m4-10/data/expert-review-dossier.json"],
         "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04"], "remaining": "须由真实具格专家针对绑定版本作答并签署；作者侧问题卡不充作意见。"},
        {"id": "T2-08", "task_phase": "2", "requirement": "按来源与实际拟用方式整理权利清权包",
         "status": "partially_prepared_external_pending",
         "evidence": "20 个规范化来源观察 ID 的 dockets、原包出处、观察权利状态与所需确认；项目已清权 0，授权记录 0。",
         "candidate_artifacts": ["data/rights-clearance-dockets.json", "docs/RIGHTS-CLEARANCE-DOCKETS.md"],
         "source_inputs": ["chengfo-v05-m4-4/data/source-rights-registry.json"], "external_gates": ["EXT-05"],
         "remaining": "需各权利人或合格法务对实际文本、译本/注疏、内部/公开/商业等范围逐项书面确认；公开可读不等于授权。"},
        {"id": "T2-09", "task_phase": "2", "requirement": "整理模型评测与人工标注包，记录模型、版本、提示词、原始响应、评分/裁决与凭证字段",
         "status": "partially_prepared_external_pending",
         "evidence": "M4-11 的 36 槽账本全 not_run；schema/模板、题目、评分和裁决字段来自原包；真实调用、原始响应、付费凭证、真实人工语义评分均 0。",
         "candidate_artifacts": ["data/observation-metrics.json", "data/external-evidence-registry.json"],
         "source_inputs": ["chengfo-v05-m4-11/records/model-call-ledger.json", "chengfo-v05-m4-11/data/qa-test-set.json"], "external_gates": ["EXT-06", "EXT-07"],
         "remaining": "用户须明确模型/提供方/费用硬上限/数据与执行授权；评分须独立具名无冲突真人和分歧裁决，不能代填。"},
        {"id": "T2-10", "task_phase": "2", "requirement": "整理用户试用伦理隐私包：同意、撤回、删除、危机转介与事件处理",
         "status": "partially_prepared_external_pending",
         "evidence": "本地协议/表单/合成流程演练材料保留；真实试用未启动、真实十类活动计数全 0；合成演练不记真实用户数据。",
         "candidate_artifacts": ["data/observation-metrics.json", "data/form-checklist.json"],
         "source_inputs": ["chengfo-v05-m4-12/data/trial-protocol.json", "chengfo-v05-m4-12/results/workflow-simulation.json"], "external_gates": ["EXT-08", "EXT-09"],
         "remaining": "需伦理/隐私/法务批准、临床危机资源专业核验及用户明确批准，之后才能招募；不得先收集再补同意。"},
        {"id": "T3-01", "task_phase": "3", "requirement": "外部原件到达后核身份/权限、范围、版本、时间并正式登记",
         "status": "external_input_not_received",
         "evidence": "external-evidence-registry 的 11 门槛均未收到；verified_evidence_records=0；登记模板不充作已收到。",
         "candidate_artifacts": ["data/external-evidence-registry.json"], "source_inputs": [], "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04", "EXT-05", "EXT-06", "EXT-07", "EXT-08", "EXT-09", "EXT-10", "EXT-11"],
         "remaining": "真实责任方提交原件/签署/授权/调用/试用记录；当前无可核原件，不能进入正式登记。"},
        {"id": "T3-02", "task_phase": "3", "requirement": "真实传统专家审阅并签署具体意见、资质范围与版本哈希",
         "status": "external_input_not_received", "evidence": "作者侧审阅准备存在；真实南传/汉传/藏传/跨传统签署记录为 0。",
         "candidate_artifacts": ["data/expert-review-dossiers.json", "data/external-evidence-registry.json"], "source_inputs": [], "external_gates": ["EXT-01", "EXT-02", "EXT-03", "EXT-04"],
         "remaining": "用户批准审阅范围/报酬/联系后，由真实具格专家提交并签署；本轮未联系任何真人。"},
        {"id": "T3-03", "task_phase": "3", "requirement": "权利人/合格法务逐来源、逐范围确认内部/公开/商业使用",
         "status": "external_input_not_received", "evidence": "公有领域/CC/网页可读仅为观察；项目清权来源 0、真实授权记录 0。",
         "candidate_artifacts": ["data/rights-clearance-dockets.json", "data/external-evidence-registry.json"], "source_inputs": [], "external_gates": ["EXT-05"],
         "remaining": "需逐项真实授权书/法律意见并核权利链、范围、版本；未发送申请或委托。"},
        {"id": "T3-04", "task_phase": "3", "requirement": "用户明确授权模型/费用上限/执行后真实评测并保留可归因记录",
         "status": "not_authorized_not_started", "evidence": "36 槽全 not_run；真实模型、付费调用、真实人工语义评分均 0；无原始模型输出可分析。",
         "candidate_artifacts": ["data/observation-metrics.json", "data/external-evidence-registry.json"], "source_inputs": ["chengfo-v05-m4-11/records/model-call-ledger.json"], "external_gates": ["EXT-06", "EXT-07"],
         "remaining": "待用户具体授权模型/提供方/费用硬上限/数据；待具名独立评分员与预算，随后才可真实运行和评分。"},
        {"id": "T3-05", "task_phase": "3", "requirement": "伦理/隐私批准及用户明确批准后真实试用，保存同意、撤回、删除证据",
         "status": "not_authorized_not_started", "evidence": "真实试用未启动；十类真实活动 0，真实学习证据记录 0；合成样例不计。",
         "candidate_artifacts": ["data/observation-metrics.json", "data/form-checklist.json"], "source_inputs": [], "external_gates": ["EXT-08", "EXT-09"],
         "remaining": "待批准研究方案与真实知情同意；不得招募、收集个人信息或编造参与记录。"},
        {"id": "T4-01", "task_phase": "4", "requirement": "仅当全部适用验收有证据、重大缺口关闭、模块无 blocked 且人工最终判断后提交可验收候选",
         "status": "external_input_not_received", "evidence": "14 验收项通过 0、11 缺口关闭 0、外部满足 0、7 blocked_source、验收完成 0；release_decision=blocked、v05_complete=false。",
         "candidate_artifacts": ["data/acceptance-matrix.json", "data/release-decision.json", "data/author-side-readiness.json"], "source_inputs": [], "external_gates": ["EXT-11"],
         "remaining": "条件未满足，不能提交“可验收”结论；当前是本地集成候选，待外部原件与人工最终判断。"},
        {"id": "T4-02", "task_phase": "4", "requirement": "报告准确阶段/阻塞证据，不把技术复验、合成样例或模板冒充最终完成",
         "status": "local_artifact_complete", "evidence": "报告、真相表、失败关闭判定与外部台账一致；真实专家/权利/模型/人工/试用为 0；未声称 V0.5 完成或正式冻结。",
         "candidate_artifacts": ["docs/REPORT.md", "data/project-truth-table.json", "data/task-traceability.json"], "source_inputs": [], "external_gates": ["EXT-11"],
         "remaining": "诚实报告不等于验收通过；未来收到真实证据仍需独立核验。"},
        {"id": "T4-03", "task_phase": "4", "requirement": "正式冻结、公开发布与收费决定保留给用户；未经授权不发送、不付费、不招募、不发布",
         "status": "not_authorized_not_started", "evidence": "授权标志全部 false；external-actions 全未执行/未发送；无发布、收费、招募、联系专家或付费调用记录；不启动 M4-14。",
         "candidate_artifacts": ["data/external-actions.json", "data/release-decision.json", "data/user-decision-pack.json"], "source_inputs": [], "external_gates": ["EXT-10", "EXT-11"],
         "remaining": "待用户明确决定是否授权相应具体动作；即使技术复验通过也不自动获得发布或冻结决定。"},
    ]
    valid_statuses = {"local_artifact_complete", "partially_prepared_external_pending",
                      "external_input_not_received", "not_authorized_not_started"}
    assert len({r["id"] for r in rows}) == len(rows)
    assert all(r["status"] in valid_statuses for r in rows)
    counts_by_status = {s: sum(1 for r in rows if r["status"] == s) for s in sorted(valid_statuses)}
    return {
        "schema_version": SCHEMA + "-task-traceability", "generated_date": DATE,
        "status": "author_side_requirement_trace_not_acceptance",
        "notice": "local_artifact_complete 仅指该行本地文档/数据已生成并自检，不代表外部门槛或课程验收通过；所有对外动作在授权前保持未执行。",
        "counts": {"requirements_traced": len(rows), "by_status": counts_by_status,
                   "real_external_gates_satisfied": 0, "release_decision": truth["overall"]["release_decision"],
                   "v05_complete": False},
        "rows": rows,
    }


def markdown_for_task_traceability(trace):
    lines = ["# 用户总任务单 → 本地交付与尚缺证据追踪", "",
             "> 这是作者侧自检追踪表，不是验收结论。`local_artifact_complete` 仅指本地文件已生成并可复核；不代表外部门槛或课程通过。", "",
             f"- 原始需求 {trace['counts']['requirements_traced']} 项；按状态计数：`{json.dumps(trace['counts']['by_status'], ensure_ascii=False)}`。",
             f"- 实际外部门槛满足 {trace['counts']['real_external_gates_satisfied']}；`release_decision={trace['counts']['release_decision']}`；V0.5 完成={trace['counts']['v05_complete']}。",
             "- 本表不能替代真实专家、法务、模型/人工评测或真实用户证据。", "",
             "| 任务需求 | 本地状态 | 已生成/核对的证据 | 尚缺与负责门槛 |",
             "|---|---|---|---|"]
    for row in trace["rows"]:
        artifacts = "<br>".join(f"[{p.split('/')[-1]}](../{p})" for p in row["candidate_artifacts"])
        gates = ", ".join(row["external_gates"]) or "—"
        text = (f"| **{row['id']}** {row['requirement']} | `{row['status']}` | "
                f"{row['evidence']}<br>交付：{artifacts} | {row['remaining']}<br>门槛：{gates} |")
        lines.append(text)
    lines += ["", "## 使用边界", "",
              "- 外部材料未到，所以 T3/T4 行不是懒惰占位，而是需真人原件、权限、签名或明确授权的真实阻塞。",
              "- 模型调用、人工评分、真实用户试用需分别授权，不能把同意一个环节自动外推为同意其他环节。",
              "- 只有真实责任方提交可核原件并完成独立复核，才可更新相应状态；本表及模板本身不计完成证据。", ""]
    return "\n".join(lines)
