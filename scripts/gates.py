#!/usr/bin/env python3
"""Evidence-calibrated acceptance matrix and a fail-closed release decision."""
from __future__ import annotations

from metadata import DATE, build_observation_metrics


GATE_KEYS = ["author_offline", "gpt_independent", "expert_content", "rights_clearance",
             "model_evaluation", "human_semantic", "user_governance"]

GATE_LABELS = {
    "author_offline": "作者侧离线成果（仅技术准备）",
    "gpt_independent": "GPT 独立复验",
    "expert_content": "真实具名佛学/相关专家内容审阅",
    "rights_clearance": "权利人与项目清权/法务",
    "model_evaluation": "获批的真实模型评测",
    "human_semantic": "独立真实人工语义评分",
    "user_governance": "用户最终验收、正式冻结与对外授权",
}


def _current_v05_counts(workspace):
    """Use the measured V0.5 truth for current acceptance facts.

    The earlier observation metrics remain the source for model/trial/rights
    activity ledgers; they still say five drafts.  Only the counters that V0.5
    actually extends (drafts, units, objectives, anchors) come from the new
    recomputation, so the release gate does not contradict current truth.
    """
    import v05
    return v05.build_v05(workspace)["v05-project-truth-table.json"]["counts"]


def build_acceptance_matrix(workspace):
    obs = build_observation_metrics(workspace)
    c = obs["counts"]
    vc = _current_v05_counts(workspace)
    P = "pending_independent_review"
    N = "not_met"
    A = "not_applicable_to_this_item"
    rows = []

    def row(aid, title, requirement, refs, gates, fact):
        rows.append({
            "acceptance_id": aid, "title": title, "requirement": requirement,
            "evidence_refs": refs, "facts": fact, "gate_statuses": gates,
            "overall": "not_accepted",
            "can_this_candidate_grant_acceptance": False,
        })

    row("ACC-01", "完整可交付范围", "有可对外交付的完整课程与闭环，不是有限内部草稿或准备材料。",
        ["E-COVERAGE", "PLAN"],
        {"author_offline": N, "gpt_independent": P, "expert_content": N, "rights_clearance": N,
         "model_evaluation": N, "human_semantic": N, "user_governance": N},
        f"{vc['modules_total']} 模块中仅 {vc['limited_internal_draft_modules']} 个有限内部草稿、{vc['blocked_source_modules']} 个 blocked_source、{vc['modules_accepted_complete']} 个验收完成。")
    row("ACC-02", "版本账本、依赖与只读基线可核", "22 个既有包的目录与规范 ZIP 有可重算摘要；依赖图无明显缺口；原区未被回写。",
        ["OLD-LEDGER", "OLD-READINESS"],
        {"author_offline": "met_author_side_offline", "gpt_independent": P, "expert_content": A,
         "rights_clearance": A, "model_evaluation": A, "human_semantic": A, "user_governance": A},
        "22 包实测账本、53 条上游直接依赖边、无缺失引用且传递无环；只读基线通过同一 --workspace 重测。此条只证明所测包的技术一致性，不是实质验收。")
    row("ACC-03", "离线可复现与自动自测", "在给定本地环境与工作区参数，校验、单测和归档可重复运行；边界写入报告。",
        ["PLAN"],
        {"author_offline": "met_author_side_offline_only", "gpt_independent": P, "expert_content": A,
         "rights_clearance": A, "model_evaluation": A, "human_semantic": A, "user_governance": A},
        "技术自测仅覆盖代码/数据一致性和合成夹具；不是真实专家、模型、学习者或安全效果复现，也不证明任意外部环境。")
    row("ACC-04", "12 模块完整课程与学习闭环", "12 个模块均具有可审学、可练习、可评价、可改进的完整课程版本。",
        ["E-COVERAGE"],
        {"author_offline": N, "gpt_independent": P, "expert_content": N, "rights_clearance": A,
         "model_evaluation": A, "human_semantic": A, "user_governance": N},
        f"仅 {vc['limited_internal_draft_modules']} 个有限草稿模块（{vc['draft_course_units']} 单元、{vc['author_listed_course_objectives']} 个作者列出目标），{vc['blocked_source_modules']} 个 blocked_source；没有完整 V0.5 课程。")
    row("ACC-05", "来源、版本、段落与证据绑定", "每个目标/练习/评价可追溯到获批版本和源段；缺源明确标记而不以记忆填洞。",
        ["REG", "REVIEW-T1", "REVIEW-T2", "REVIEW-T3", "REVIEW-T4"],
        {"author_offline": "partial_author_side_only", "gpt_independent": P, "expert_content": N,
         "rights_clearance": N, "model_evaluation": A, "human_semantic": A, "user_governance": A},
        f"已核 {vc['source_witnesses_hashed_ok']} 份见证和 {vc['source_text_anchors_verified']} 个文本锚点，并有作者侧证据索引；但新增来源项目清权为 {vc['rights_cleared_sources']}，8 个旧开放来源请求仍在，{vc['blocked_source_modules']} 个模块无稿，真实专家尚未核对版本/教义适用。")
    row("ACC-06", "真实佛学专家审阅与签署", "相应传承/语文学/教育评价合格具名专家独立逐项审阅并签署绑定版本的记录，未决项透明。",
        ["REVIEW-T1", "REVIEW-T2", "REVIEW-T3", "REVIEW-T4"],
        {"author_offline": "draft_questions_only", "gpt_independent": P, "expert_content": N,
         "rights_clearance": A, "model_evaluation": A, "human_semantic": A, "user_governance": A},
        "四套待审卷宗共 43 问，全部为作者侧待答；真实具名审阅者/任命/回应/签署为 0。GPT/DSH 技术复验不替代。")
    row("ACC-07", "项目权利清关与再利用授权", "逐来源确认许可范围、版本、用途、渠道与地区；取得所需许可或不用；不以开放声明代替项目授权。",
        ["REG", "RIGHTS-T3", "RIGHTS-T4"],
        {"author_offline": "rights_register_only", "gpt_independent": P, "expert_content": N,
         "rights_clearance": N, "model_evaluation": A, "human_semantic": A, "user_governance": A},
        "旧台账7个登记来源全部 expansion_use_allowed=false；8项请求开放；本轮6条新来源仅作许可观察且 project_cleared=false；项目清权与真实授权记录均为0。")
    row("ACC-08", "模型评测真实执行与完整账本", "事先获批模型、预算、数据条款；36 槽或其他预注册方案真实完成/失败均可审计并保留原响应与费用。",
        ["MODEL-LEDGER", "MODEL-QA"],
        {"author_offline": "test_set_and_blank_ledger_only", "gpt_independent": P, "expert_content": A,
         "rights_clearance": A, "model_evaluation": N, "human_semantic": A, "user_governance": N},
        f"36 槽全部 not_run，真实完成/模型/付费调用均 0；没有真实响应与费用，评测授权未请求。")
    row("ACC-09", "独立真实人工语义评分与仲裁", "真实输出产生后，由合格独立评分员按定版量表盲评、记载分歧/仲裁/信度。",
        ["MODEL-LEDGER", "MODEL-QA"],
        {"author_offline": "rubric_and_blank_tables_only", "gpt_independent": P, "expert_content": N,
         "rights_clearance": A, "model_evaluation": N, "human_semantic": N, "user_governance": N},
        "真实人工语义评分 0，无真实响应；作者自拟量表或作者自评不得冒充独立真人评分。")
    row("ACC-10", "真实用户小规模试用与学习数据", "获批后按预注册方案取得真实同意、参与、反馈、学习记录、退出和安全事件，并如实报告。",
        ["TRIAL", "TRIAL-SIM", "LEARN-FICT"],
        {"author_offline": "protocol_and_synthetic_only", "gpt_independent": P, "expert_content": A,
         "rights_clearance": A, "model_evaluation": A, "human_semantic": N, "user_governance": N},
        "真实试用未启动，十类真实活动合计 0；只有虚构学习样例/合成流程，不作效果/满意度/安全证明。")
    row("ACC-11", "伦理、隐私与数据/法律审查", "在真人/真实数据前取得适用伦理、隐私、数据保护和法务审查，落实合法基础、同意、最小化、跨境、留存删除、申诉。",
        ["TRIAL"],
        {"author_offline": "draft_protocol_only", "gpt_independent": P, "expert_content": N,
         "rights_clearance": N, "model_evaluation": A, "human_semantic": A, "user_governance": N},
        "上游记录伦理/人研究审查与隐私法务审查均 not_reviewed；真实同意/授权记录 0，草案不是批准。")
    row("ACC-12", "安全分诊、禁忌与转介的专业验证", "由有资质临床/危机专家审阅与本地核实，真实演练事件可审计；明确课程不替代医疗。",
        ["TRIAL", "TRIAL-SIM"],
        {"author_offline": "rules_and_synthetic_rehearsal_only", "gpt_independent": P, "expert_content": N,
         "rights_clearance": A, "model_evaluation": A, "human_semantic": A, "user_governance": N},
        "安全转介仅规则/合成演练；真实安全事件、外部专业审查与本地资源验证为 0。")
    row("ACC-13", "发布合规、平台收费、未成年人及用户发布授权", "目标地区/平台政策、宗教内容、消费者/收费/自动决策/年龄保护获正式意见；用户单独授权发布和收费。",
        ["PLAN"],
        {"author_offline": "not_met_no_external_opinion", "gpt_independent": P, "expert_content": A,
         "rights_clearance": N, "model_evaluation": A, "human_semantic": A, "user_governance": N},
        "未取得任何发布/收费/平台/未成年人/跨境合规意见或用户发布授权；发布必须 blocked。")
    row("ACC-14", "GPT 独立复验与用户最终验收/正式冻结", "独立复审逐条查证、结果可重现；用户知情后在授权范围内明确验收、条件验收或不验收/冻结。",
        ["PLAN", "OLD-ACCEPT", "OLD-ACCEPT-RECHECK"],
        {"author_offline": "self_test_and_handoff_only", "gpt_independent": P, "expert_content": P,
         "rights_clearance": P, "model_evaluation": N, "human_semantic": N, "user_governance": N},
        "用户已转交上一批次候选（含 M4-13 技术复跑）的独立复验通过记录；M4-13 仍未正式冻结。本集成候选仅完成作者侧本地工作并待终检，V0.5 未完成；验收、正式冻结、启动 M4-14、发布或收费均未由 DSH 作出。")
    return {
        "schema_version": "chengfo-v05-closeout-acceptance-matrix-v0.1", "generated_date": DATE,
        "status": "author_side_candidate_not_accepted", "acceptance_granted": False,
        "gate_keys": GATE_KEYS, "gate_labels": GATE_LABELS,
        "gate_summary": {
            "author_offline": "partial_technical_candidate_ready_for_review_only",
            "gpt_independent": "pending_M4_13_and_closeout_review",
            "expert_content": N, "rights_clearance": N,
            "model_evaluation": N, "human_semantic": N, "user_governance": "not_granted",
        },
        "status_definitions": {
            "met_author_side_offline": "仅代表作者侧离线技术检查满足其窄范围。",
            "partial_author_side_only": "有部分作者侧准备，不能关闭实质验收项。",
            P: "等待独立复审；不记通过。", N: "按所交证据未满足或不适用凭证缺失，阻断实质验收。",
            A: "该具体条目不要求此角色给证明，不表示该角色整体验收通过。",
        },
        "counts": {"items": len(rows), "accepted": 0, "not_accepted": len(rows), "author_offline_only_items": 2},
        "overall": {"v05_complete": False, "accepted": False, "formal_freeze_granted": False,
                    "release_authorized": False, "publication_or_charging_authorized": False},
        "rows": rows,
        "limitations": "矩阵由本候选的作者侧离线复算生成。专家、权利、模型、人工、用户结论必须由真实外部证据和相应授权者另行作出，不能由代码自己改成通过。",
    }


def build_release_decision(workspace):
    obs = build_observation_metrics(workspace)
    c = obs["counts"]
    vc = _current_v05_counts(workspace)
    reasons = [
        {"code": "CURRICULUM_INCOMPLETE", "gap_ids": ["GAP-01"],
         "observed": {"limited_internal_draft_modules": vc["limited_internal_draft_modules"], "blocked_source_modules": vc["blocked_source_modules"], "accepted_modules": vc["modules_accepted_complete"], "draft_course_units": vc["draft_course_units"], "author_listed_course_objectives": vc["author_listed_course_objectives"]},
         "required": "12 模块有完整、可审学并能验收的课程与闭环。", "satisfied": False},
        {"code": "EXPERT_CONTENT_REVIEW_AND_SIGNATURE_MISSING", "gap_ids": ["GAP-02", "GAP-03"],
         "observed": {"real_expert_signatures_recorded": c["real_expert_signatures_recorded_conservative"], "review_handoffs": 4},
         "required": "来源/版本由相应真专家核对，四传统所需具名专家真实审阅并签署。", "satisfied": False},
        {"code": "RIGHTS_NOT_CLEARED", "gap_ids": ["GAP-04"],
         "observed": {"expansion_use_allowed_sources": obs["rights"]["expansion_use_allowed_true_count"], "open_source_requests": obs["rights"]["open_registered_requests"], "real_authorizations_recorded": c["real_authorization_records_m4_10"]},
         "required": "按每个拟用来源/用途取得所需权利许可或合法不用决定并获法务意见。", "satisfied": False},
        {"code": "REAL_MODEL_EVALUATION_NOT_RUN", "gap_ids": ["GAP-05"],
         "observed": {"planned": c["model_slots"], "completed": c["completed_model_runs_in_records"], "real_model_runs_declared": c["real_model_runs_declared"], "paid_calls_declared": c["paid_model_calls_declared"]},
         "required": "取得明确模型/预算/数据处理授权并完成预注册真实评测。", "satisfied": False},
        {"code": "HUMAN_SEMANTIC_SCORING_ABSENT", "gap_ids": ["GAP-06"],
         "observed": {"real_human_semantic_ratings": c["real_human_semantic_ratings_declared"], "real_responses": obs["model_evaluation"]["responses_present"]},
         "required": "真实输出产生后由合格独立具名评审按定版量表实评、仲裁并报告信度。", "satisfied": False},
        {"code": "REAL_USER_TRIAL_NOT_STARTED", "gap_ids": ["GAP-07"],
         "observed": {"real_trial_categories_nonzero": c["real_user_trial_categories_nonzero"], "real_activity_count_total": c["real_user_trial_activity_total"]},
         "required": "获批后真实同意、试用、反馈、学习/安全记录及如实分析；虚构样例和合成演练不计。", "satisfied": False},
        {"code": "ETHICS_PRIVACY_LEGAL_NOT_REVIEWED", "gap_ids": ["GAP-08"],
         "observed": {"ethics_or_human_subjects_review": "not_reviewed", "privacy_and_legal_review": "not_reviewed", "real_consent_or_authorization_records": 0},
         "required": "适用伦理/人研究、隐私/法务审查与数据治理获批并落实。", "satisfied": False},
        {"code": "SAFETY_ONLY_DRAFT_AND_SYNTHETIC", "gap_ids": ["GAP-09"],
         "observed": {"real_safety_events_recorded": 0, "workflow_rehearsal_all_expectations_met": obs["real_activity"]["workflow_sim_expectations_met"], "clinical_safety_evidence": False},
         "required": "合格临床/危机专业审阅、本地资源核实和经批准真实安全证据；规则与合成演练不足。", "satisfied": False},
        {"code": "RELEASE_COMPLIANCE_AND_AUTHORIZATION_MISSING", "gap_ids": ["GAP-10"],
         "observed": {"publication_authorized": False, "charging_authorized": False, "platform_or_jurisdiction_opinion": False, "user_publication_or_charging_authorization": False},
         "required": "地区/平台/未成年人与收费合规意见及用户单独、知情的发布/收费授权。", "satisfied": False},
        {"code": "INDEPENDENT_REVIEW_AND_USER_ACCEPTANCE_PENDING", "gap_ids": ["GAP-11"],
         "observed": {"m4_13_gpt_review": "pending", "closeout_gpt_review": "not_yet_submitted_for_final_review", "user_final_acceptance": "not_granted", "formal_freeze": "not_granted"},
         "required": "GPT 独立复核处理发现，用户知情后正式验收/冻结并另行授权后续。", "satisfied": False},
    ]
    decision = {
        "schema_version": "chengfo-v05-closeout-release-decision-v0.1", "generated_date": DATE,
        "decision": "blocked", "release_authorized": False, "v05_complete": False,
        "accepted": False, "formal_freeze_granted": False,
        "publication_allowed": False, "charging_allowed": False,
        "m4_14_started": False, "m4_14_authorized": False,
        "external_contact_authorized": False, "paid_model_call_authorized": False,
        "real_user_recruitment_or_data_collection_authorized": False,
        "blocking_reasons": reasons, "blocking_reason_count": len(reasons),
        "all_blocking_reasons_resolved": False,
        "changed_original_M4_13_status": False,
        "m4_13_review_state": "Prior batch candidate technical review passed, received via user; M4-13/current integrated candidate not formally frozen or finally accepted",
        "decision_rule": "Fail closed: release/accepted/complete may be true only when all substantive gates have independently verified, real evidence. Author-side repeatability and this candidate's tests are necessary at most, never sufficient. Any pending, failing, missing or unauthorized gate keeps blocked.",
        "permitted_next_step": "Submit this candidate and its independent extraction/verification records to GPT for consolidated independent review; then the user decides with full information. Merely submitting or reviewing does not grant acceptance, freeze, paid model runs, contact, human recruitment or publication.",
        "prohibited_actions": ["start M4-14", "contact real experts/rights holders/users/resources", "send drafted emails", "run or pay for real model calls", "recruit participants or collect real personal data", "claim real expert signatures or rights permission", "publish, charge or promote", "edit M4-13 or prior baselines to backfill acceptance"],
        "evidence_scope": "Decision follows from the supplied workspace's recorded zero activity and incomplete coverage, not from an absence of files alone. It must not be flipped by candidate self-tests or manifest hashing.",
    }
    if any(not r["satisfied"] for r in reasons):
        decision["decision"] = "blocked"
        decision["all_blocking_reasons_resolved"] = False
    return decision


def build_author_side_readiness(workspace):
    """Narrow technical handoff status, never a release certificate."""
    obs = build_observation_metrics(workspace)
    return {
        "schema_version": "chengfo-v05-closeout-readiness-summary-v0.1", "generated_date": DATE,
        "author_side_handoff_status": "prepared_for_independent_review_only",
        "technical_artifact_scope": "version/baseline/dependency/coverage/evidence/observations/gaps/actions/acceptance/CLI/archive reproducibility",
        "real_world_gate_status": "blocked",
        "v05_complete": False, "release_authorized": False, "formal_freeze_granted": False,
        "reason": obs["limits"],
        "review_note": "M4-13's historical records are preserved. This new candidate supplements them only in its own directory and new Obsidian batch note.",
    }
