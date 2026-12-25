#!/usr/bin/env python3
"""V0.5 deepening: witness-backed limited courses, truth and gap progress.

This module adds author-side evidence and drafts only.  It does not edit any
historical work package or turn local research into real-world acceptance.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import common
import v05_course
import v05_sources

DATE = "2026-12-24"
TRUTH_FILE = "v05-project-truth-table.json"

GAP_PROGRESS = {
    "GAP-01": ("在既有6单元上新增4个有限内部课程单元，共10个；9模块有内部草稿、3模块仍 blocked_source。", "课程覆盖仍有限，未完成全12模块，亦无真实学习者完成或学习成效证据；不关闭。"),
    "GAP-02": ("11份原始见证哈希及28个文本锚点经脚本核对，新增6条来源线索并有逐字定位；澄清T1925非心经直接注疏。", "仍无具格佛学专家逐义审定、原典校勘签署或全范围来源闭环；不以作者核对替代专家审阅。"),
    "GAP-03": ("新增可用逐行证据的专家审阅底稿与四份课程目标供核对。", "真实佛学专家未任命、未受联系、未审、未签署；计数0。"),
    "GAP-04": ("新增来源均列许可观察、项目未清权；未将CC/公开网页误报授权。", "项目逐来源清权、授权书与再利用许可未取得；不关闭。"),
    "GAP-05": ("使新课程目标与题目可以对应真实模型评测协议；仅为本地可测草稿。", "未获评测授权、无付费调用、36模型槽仍全not_run，真实模型调用0。"),
    "GAP-06": ("新增题目带作者侧答案与量规，可供未来独立盲评设计。", "无独立真实评分者、盲评或仲裁，真实人工语义评分0。"),
    "GAP-07": ("新课程明确限定内部草稿，不向真人展示或招募。", "真实用户、知情同意、学习反馈与成效数据仍0。"),
    "GAP-08": ("补齐本地证据来源和用途边界，继续不收集个人数据。", "伦理、隐私、法务批准未获真实责任方签署；不关闭。"),
    "GAP-09": ("保留安全规则与流程演练，不把新增课程用作临床干预。", "安全转介未经专业验证，真实个案/服务证据0。"),
    "GAP-10": ("文档明确普通公开/非商业许可观察不等于发布授权。", "平台收费、发布合规、用户发布授权未落实；发布仍blocked。"),
    "GAP-11": ("新增V0.5 deepened候选供独立技术复验，统一入口可重算。", "作者侧复跑不等于独立验收、正式冻结或用户最终批准；未完成。"),
}


def _prior(root, needed, prior):
    if prior is not None:
        return prior
    out = {}
    for name in needed:
        path = root / "data" / name
        if path.is_file():
            out[name] = common.read_json(path)
    return out


def build_evidence_join(verification, pack, sources):
    """Bind each new module to anchors, witness hashes, and unclosed gates."""
    ev = {e["evidence_id"]: e for e in verification["evidence"]}
    src = {s["source_id"]: s for s in sources["new_sources"]}
    rows = []
    for mod in pack["modules"]:
        ids = []
        for lesson in mod["lessons"]:
            for obj in lesson["objectives"]:
                ids.extend(obj["evidence_ids"])
        ids = sorted(set(ids))
        rows.append({
            "module_id": mod["module_id"], "course_id": mod["course_id"],
            "title": mod["title"], "limited_draft": True, "accepted": False,
            "evidence_ids": ids, "anchors_verified": all(ev.get(i, {}).get("verified") for i in ids),
            "sources": [{"source_id": s, "witness_rel": src[s]["witness_rel"],
                         "project_cleared": src[s]["project_cleared"],
                         "rights_observed_only": src[s]["rights_observed"]}
                        for s in mod["source_ids"]],
            "expert_review_received": False, "real_human_semantic_score": False,
            "real_learner_activity": False,
        })
    count_anchors = sum(len(r["evidence_ids"]) for r in rows)
    return {
        "schema_version": "chengfo-v05-evidence-join-v0.5", "generated_date": DATE,
        "status": "author_side_text_anchors_verified_not_expert_accepted",
        "rows": rows, "counts": {"modules_joined": len(rows), "distinct_anchor_uses": count_anchors,
                                  "verified_anchor_uses": count_anchors if all(r["anchors_verified"] for r in rows) else 0,
                                  "project_cleared": 0, "expert_reviews": 0},
        "boundary": "行号命中与哈希证明的是文本定位和字节稳定，不是义理正确、项目授权或教学有效。T1925不进入直接心经注疏对读证据。",
    }


def build_gap_progress(prior_gaps):
    rows = []
    for g in prior_gaps["gaps"]:
        local, remaining = GAP_PROGRESS[g["gap_id"]]
        rows.append({"gap_id": g["gap_id"], "title": g["title"],
                     "status": "open", "blocking": True,
                     "local_progress": local, "remaining_external_or_final_need": remaining,
                     "real_world_closure_evidence_received": False})
    return {
        "schema_version": "chengfo-v05-gap-progress-v0.5", "generated_date": DATE,
        "status": "all_11_gaps_remain_open_despite_local_progress",
        "rows": rows, "counts": {"total": len(rows), "open": len(rows), "closed": 0,
                                 "with_local_progress": len(rows), "real_world_evidence_received": 0},
        "warning": "任何“有进展”仅表示作者做了本机工作，不等于对应阻断关闭。",
    }


def build_v05(workspace, root=None, prior=None):
    """Return new data payloads.  Pure derivation; caller decides when to write."""
    root = Path(root or Path(__file__).resolve().parent.parent).resolve()
    prior = _prior(root, ["project-truth-table.json", "gap-register.json", "rights-clearance-dockets.json",
                          "external-evidence-registry.json", "observation-metrics.json"], prior)
    old = prior["project-truth-table.json"]
    verification = v05_sources.verify_witnesses(root)
    if verification["errors"]:
        raise ValueError("V0.5 source witness verification failed: " + "; ".join(verification["errors"][:5]))
    # The sources builder duplicates deterministic verification data; avoid
    # reading it from disk before it has ever been generated.
    src = v05_sources.build_sources(root)
    sources = src["source-discovery.json"]
    pack = v05_course.build_course_pack(verification)
    if pack["issues"]:
        raise ValueError("V0.5 course evidence join failed: " + "; ".join(pack["issues"][:5]))
    join = build_evidence_join(verification, pack, sources)
    gaps = build_gap_progress(prior["gap-register.json"])

    new_by_id = {m["module_id"]: m for m in pack["modules"]}
    rows = []
    for oldrow in old["modules"]:
        row = copy.deepcopy(oldrow)
        mid = row["module_id"]
        if mid in new_by_id:
            m = new_by_id[mid]
            lesson = m["lessons"][0]
            row.update({
                "deliverable_state": "limited_internal_draft_not_for_learners",
                "acceptance_status": "not_accepted", "v05_complete": False,
                "track": m["tradition"], "level": m["target_level"],
                "author_drafted_objective_count": len(lesson["objectives"]),
                "draft_unit_ids": [lesson["lesson_id"]],
                "course_or_design": {"v05_course": True, "course_id": m["course_id"], "title": m["title"],
                                     "source_ids": m["source_ids"], "scope_boundary": m["scope_boundary"],
                                     "review_status": m["review_status"], "project_rights_cleared": False,
                                     "expert_review_received": False, "real_learning_evaluation": False},
                "v05_note": "作者依据已定位原典新增的有限内部草稿；只新增内容，不继承任何外部验收。",
            })
            # The predecessor 0.4 snapshot marked these modules as having no
            # course draft at all.  Once the witness-backed limited draft is
            # added above, the current 0.5 row must stop repeating that old
            # blocker in its derived dimensions and blocker list.  Keep the
            # original M4-4 source-request context verbatim: an existing draft
            # does not mean the open request was closed, cleared or reviewed.
            dims = dict(row.get("dimensions", {}))
            dims["sources"] = "limited_internal_source_drafts"
            dims["course"] = "limited_internal_draft_not_for_learners"
            row["dimensions"] = dims
            row["blocked_source_reason"] = None
            blockers = ["有限内部草案；缺真实专家签署、清权、模型/人工评测与真实学习证据。"]
            uncovered_goals = row.get("source_registry_context", {}).get("uncovered_framework_objectives") or []
            if uncovered_goals:
                blockers.append("框架中尚未被作者课程覆盖的目标：" + "；".join(uncovered_goals) + "。")
            if row.get("source_registry_context", {}).get("open_requests"):
                blockers.append("M4-4 原来源请求仍登记为开放或未核实；本稿仅基于本包已归档见证，不表示来源请求关闭、项目清权、专家认可或验收。")
            row["blockers"] = blockers
        else:
            row["v05_note"] = "沿用先前候选的本地状态；本轮未对其课程或原典作新的专家验收。"
        rows.append(row)
    limited = [r for r in rows if r.get("deliverable_state") == "limited_internal_draft_not_for_learners"]
    blocked = [r for r in rows if r.get("deliverable_state") == "blocked_source_no_course_draft"]
    accepted = [r for r in rows if r.get("acceptance_status") == "accepted"]
    if len(rows) != 12 or len(limited) != 9 or len(blocked) != 3 or accepted:
        raise ValueError(f"V0.5 truth self-check failed: rows={len(rows)} limited={len(limited)} blocked={len(blocked)} accepted={len(accepted)}")
    counts = copy.deepcopy(old["counts"])
    units = sum(len(r.get("draft_unit_ids", [])) for r in limited)
    objs = sum(r.get("author_drafted_objective_count", 0) for r in limited)
    counts.update({
        "limited_internal_draft_modules": len(limited), "blocked_source_modules": len(blocked),
        "blocked_modules": len(blocked),
        "draft_course_units": units, "author_listed_course_objectives": objs,
        "modules_accepted_complete": 0, "gaps_open": 11, "gaps_closed": 0,
        "acceptance_items": prior["acceptance-matrix.json"]["counts"]["items"] if "acceptance-matrix.json" in prior else 14,
        "acceptance_items_accepted": 0, "external_gates_satisfied": 0,
        "real_expert_signatures": 0, "rights_cleared_sources": 0, "real_model_runs": 0,
        "real_human_semantic_ratings": 0, "real_user_trial_activities": 0,
        "new_limited_draft_modules": pack["counts"]["new_limited_draft_modules"],
        "new_draft_course_units": pack["counts"]["new_draft_course_units"],
        "new_author_objectives": pack["counts"]["new_author_objectives"],
        "new_assessment_items": pack["counts"]["new_assessment_items"],
        "source_witnesses_hashed_ok": verification["counts"]["hashes_ok"],
        "source_text_anchors_verified": verification["counts"]["anchors_ok"],
        "gap_rows_with_local_progress": gaps["counts"]["with_local_progress"],
    })
    overall = copy.deepcopy(old["overall"])
    overall.update({"release_decision": "blocked", "release_authorized": False, "v05_complete": False,
                    "final_acceptance": False, "formal_freeze_granted": False, "m4_14_started": False,
                    "all_scoped_goals_have_sufficient_evidence": False, "material_issues_closed": False})
    truth = {
        "schema_version": "chengfo-v05-project-truth-v0.5-author-side",
        "generated_date": DATE,
        "status": "limited_drafts_and_local_evidence_extended_real_acceptance_still_zero",
        "authoritative_for_v05_reporting": True,
        "predecessor_truth_snapshot": "data/project-truth-table.json is preserved as the earlier five-draft snapshot; it remains intentionally unchanged and is not the current V0.5 count.",
        "overall": overall, "counts": counts, "modules": rows,
        "local_deepening": {
            "module_ids_with_new_drafts": pack["new_module_ids"],
            "new_author_objectives": pack["counts"]["new_author_objectives"],
            "new_assessment_items_with_author_key": pack["counts"]["new_assessment_items"],
            "real_human_semantic_ratings": 0,
            "new_external_evidence_received": 0,
        },
        "gap_counts": gaps["counts"],
        "evidence_limits": "新增的是作者侧原典核对、课程草稿、答案与量规；没有真实专家、项目授权、模型评测、人工盲评、真实学习者或发布/收费授权。",
    }
    return {
        "witness-verification.json": verification,
        "source-discovery.json": sources,
        "v05-course-pack.json": pack,
        "v05-evidence-join.json": join,
        TRUTH_FILE: truth,
        "v05-gap-progress.json": gaps,
    }


def markdown_for_v05(data):
    """Reader-facing docs from the same computed data; not acceptance."""
    truth = data[TRUTH_FILE]
    c = truth["counts"]
    v = data["witness-verification.json"]
    s = data["source-discovery.json"]
    g = data["v05-gap-progress.json"]
    p = data["v05-course-pack.json"]
    out = {}
    out["docs/V05-DEEPENING-REPORT.md"] = f"""# 成佛 V0.5 本地深化报告（作者侧）

日期：{DATE}。状态：**本地工作已新增；真实验收仍为零；发布 `blocked`；V0.5 未完成。**

## 新增了什么

- **原典见证**：归档并核对 {v['counts']['witnesses_expected']} 份原始网络见证，哈希通过 {v['counts']['hashes_ok']}；{v['counts']['evidence_anchors']} 个文本锚点通过 {v['counts']['anchors_ok']}。它们来自 SuttaCentral Bilara 的固定提交和 CBETA XML 的固定提交，另有法句经注页面的可选小段。详见 `source-discovery.json` 与 `witness-verification.json`。
- **课程草稿**：新增 {p['counts']['new_draft_course_units']} 个有限内部单元（T1-L2、T1-L3、T2-L2、T2-L3），新增 {p['counts']['new_author_objectives']} 个作者列出目标与 {p['counts']['new_assessment_items']} 道作者侧题目。每个目标与正文/测评有逐字文本证据键，作者侧客观题带答案，开放题带量规与参考答案。
- **项目实况**：12 模块中 {c['limited_internal_draft_modules']} 个有限内部草稿、{c['blocked_source_modules']} 个仍 `blocked_source`、{c['modules_accepted_complete']} 个验收完成；草稿单元 {c['draft_course_units']} 个、作者列出目标 {c['author_listed_course_objectives']} 个（统计口径未统一，不是达标率）。
- **外部闭环**：真实专家签名/审校 0、项目清权 0、真实模型调用 0、真实人工语义评分 0、真实用户试用活动 0。新增文本与题目不能被算进这些指标。

## 四份新有限单元

| 模块 | 限定的主题/范围 | 证据基础 | 状态 |
|---|---|---|---|
| T1-L2 从筏喻到中道 | MN 22、SN 12.15、SN 56.11 的本地短段 | 巴利根文本三经的段落 | 作者草稿，待审 |
| T1-L3 注释怎么读 | Dhammapada-Aṭṭhakathā Yamakavagga 第一颂及注释开头 | 一个注释页面的短段 | 作者草稿，待审 |
| T2-L2 天台三观读心经一句 | 明大文述《般若心經正眼》X0549，法藏略疏 T1712 局部对照 | CBETA XML 精确页栏行 | 作者草稿，待审 |
| T2-L3 天台与华严局部对读 | 仅两疏相关段落；不将 T1925 冒充心经疏 | X0549/T1712 的行级锚点 | 作者草稿，待审 |

## 必须保留的边界

1. **T1-L3 仍只是单章有限内部试点。** 新增材料不把原来“完整的深入级南传课程”范围悄然缩小成已验收范围；若未来要以单章试点扩大，必须重新由用户/专家厘清范围，本包不做该决定。
2. **T2 对比不宣称全宗同异。** X0549 注者题署是明代大文，文中提到天台大师；T1712 是法藏疏并转引智者大师，不能三者混同。T1925虽是真天台资料，但不是《心经》直接注疏，不进直接对读证据。
3. **权利未清。** 公开、CC、非商业等页面观察只是事实记录，不是本项目再利用、翻译、发布或收费许可。未传播给任何学习者。
4. **旧快照不动。** `data/project-truth-table.json` 保留上一版5草稿的口径，留给历史核对；当前 V0.5 请读 `data/v05-project-truth-table.json`。旧冻结、M1至M4-13原包及M4-13复查记录均未修改。
5. **定位口径有限。** 新增的 CBETA 题名、译者、述者、五章和三观引文分别绑定原始 `<lb>` 行；法句经注只引所标短语及选择器节点（节点序包含标题与数字节点，不等于正文段号），不是全章或全注释传统；Pali 根文本不冒充现代英译的授权。

## 重算与复验

在候选根运行 `python3 chengfo.py truth --workspace /Users/ray/Documents` 可核对新真相；`validate` 会重算课程与哈希并核验。离线自测、manifest、ZIP 和独立解压复验只证明本机产物一致，不等于佛学专家核定、真实学习效果或发布许可。
"""

    lines = ["# V0.5 十一项缺口进展表（全部仍未关闭）", "",
             f"日期：{DATE}。{g['counts']['open']} 项开放、{g['counts']['closed']} 项关闭；每项都有作者侧本地进展，但真实外部闭环证据仍为 {g['counts']['real_world_evidence_received']}。", "",
             "| 缺口 | 名称 | 本轮本地进展 | 仍未关闭的原因 | 状态 |", "|---|---|---|---|---|"]
    for r in g["rows"]:
        lines.append(f"| {r['gap_id']} | {r['title']} | {r['local_progress']} | {r['remaining_external_or_final_need']} | `{r['status']}` |")
    lines += ["", "## 发布与下一步", "",
              "- 发布判定必须是 `blocked`；V0.5 未完成；M4-14 未启动。",
              "- 不联系真人、不调用付费模型、不伪造专家/授权/学习者/评分记录。",
              "- 只有用户明确决定范围并提交真实原件，才可逐项讨论关闭。"]
    out["docs/V05-GAP-PROGRESS.md"] = "\n".join(lines) + "\n"
    return out
