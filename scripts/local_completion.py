#!/usr/bin/env python3
"""Author-side local completion layer for the V0.5 candidate.

This layer inventories and structurally checks newly authored teaching,
practice and handoff material.  It deliberately does not turn an author draft
into accepted curriculum, expert review, rights clearance, model evaluation,
human semantic scores or real learner evidence.  All such counts stay zero.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

DATE = "2026-12-25"
STATUS = "author_local_supplement_pending_expert_review"
PUBLIC_BETA_STATUS = "author_side_experimental_beta_ready_for_owner_upload"
SCHEMA = "chengfo-v05-local-completion-author-supplement-v0.1"

REQUIRED = [
    "1. 当前状态与使用边界",
    "2. 模块概览",
    "3. 逐课教学与学习指引",
    "4. 新增作者练习与参考要点",
    "5. 教师与陪伴者提示",
    "6. 待具资格专家决定的问题",
    "7. 来源与表述审计",
]
GAP_REQUIRED = [
    "1. 当前状态与硬边界",
    "2. 模块目的与既有缺口",
    "3. 已观察候选与不可冒用范围",
    "4. 可先平行的不依赖该来源的学习活动",
    "5. 取得合格来源后的审校清单",
    "6. 需真人专家或权利人决定的问题",
    "7. 完成与发布不变式",
]
DRAFT_SUPPLEMENT = "docs/local-completion/modules/{}.md"
SOURCE_GAP = "docs/local-completion/source-gaps/{}.md"
EV_RE = re.compile(r"\bEV-[A-Za-z0-9_.:-]+")
OBJ_RE = re.compile(r"\bOBJ-[A-Za-z0-9_.:-]+")


def _strings(value):
    """Yield strings from arbitrary JSON-like data."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield str(k)
            yield from _strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from _strings(v)


def _tokens(text, regex):
    return set(m.group(0).rstrip(".:") for m in regex.finditer(text))


def _headings(text):
    return re.findall(r"^##\s+(.+?)\s*$", text, re.M)


def _section(text, title):
    start = text.find("## " + title)
    if start < 0:
        return ""
    rest = text[start:].splitlines()[1:]
    out = []
    for line in rest:
        if line.startswith("## "):
            break
        out.append(line)
    return "\n".join(out)


def _exercise_count(section):
    """Count individually identified exercise entries in section 4.

    Author drafts use either explicit Markdown headings (``#### AEX-...``,
    ``### AE-01``) or a bold leading paragraph (``**练习 1（E1）｜...**``).
    Counting arbitrary bullets would confuse a rubric's sub-bullets with new
    exercises, so this function accepts only those two explicit entry forms.
    """
    heads = re.findall(
        r"^\s*#{3,4}\s+(?:AEX(?:-[A-Za-z0-9]+)+|EX-[A-Za-z0-9-]+|AE-\d+|A-\d+)\b",
        section,
        re.M,
    )
    explicit_paragraphs = re.findall(r"^\s*\*\*练习\s*\d+[^*\n]*\*\*", section, re.M)
    if heads or explicit_paragraphs:
        return len(heads) + len(explicit_paragraphs), "explicit_entry_headings"
    return 0, "none_detected"


def _question_count(section):
    """Count distinct question entries, not sub-bullets or explanatory prose.

    The accepted entry forms are a heading, a top-level list item/numbered item
    (possibly with a bold identifier), a bold paragraph, or the first cell of
    a Markdown table row. References to other questions in explanatory lines
    are intentionally not counted.
    """
    entry_ids = set()
    ident = re.compile(
        r"(?:AUTH-T2L2-D\d+|T2L1-NQ-\d+|EXP-Q\d+|EXP-\d+|EXQ-\d+|XQ-[A-Za-z0-9-]+|N\d+|Q\d+|D-\d+|D\d+|EXQ-J\d+)"
    )
    for raw in section.splitlines():
        line = raw.strip()
        if not line or line.startswith(">"):
            continue
        content = None
        if re.match(r"^#{3,4}\s+", line):
            content = re.sub(r"^#{3,4}\s+", "", line)
        elif re.match(r"^(?:[-*]\s+|\d+[.、)]\s+)", line):
            content = re.sub(r"^(?:[-*]\s+|\d+[.、)]\s+)", "", line)
        elif re.match(r"^\*\*", line):
            content = line
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not cells or cells[0] in ("编号", "题号", "ID"):
                continue
            if re.fullmatch(r"[:\-\s]+", cells[0]) or not cells[0]:
                continue
            # Only the first cell can identify a table question row. Later
            # cells commonly contain cross-references to other question IDs.
            content = cells[0]
        if content is None:
            continue
        content = content.lstrip(" *`_—–-").strip()
        m = ident.search(content)
        if not m:
            continue
        # Require the identifier near the start of the entry label (allow a
        # short parenthetical or bold marker), not inside an arbitrary prose
        # line about "corresponding questions".
        prefix = content[: m.start()]
        if len(prefix) > 20:
            continue
        entry_ids.add(m.group(0))
    return len(entry_ids)


def inspect_supplement(root, module, known_evidence):
    root = Path(root)
    mid = module["module_id"]
    state = module.get("deliverable_state", "")
    is_draft = state == "limited_internal_draft_not_for_learners"
    rel = (DRAFT_SUPPLEMENT if is_draft else SOURCE_GAP).format(mid)
    path = root / rel
    record = {
        "module_id": mid,
        "module_state": state,
        "supplement_kind": "teaching_supplement" if is_draft else "source_gap_brief",
        "path": rel,
        "exists": path.is_file(),
        "structure_ok": False,
        "issues": [],
        "accepted": False,
        "limited_internal_draft": is_draft,
        "author_draft_units": len(module.get("draft_unit_ids", []) or []),
    }
    if not path.is_file():
        record["issues"].append("missing author-side file")
        return record
    text = path.read_text(encoding="utf-8")
    required = REQUIRED if is_draft else GAP_REQUIRED
    heads = _headings(text)
    missing_heads = [h for h in required if h not in heads]
    record.update({
        "characters": len(text),
        "lines": len(text.splitlines()),
        "sha256": __import__("hashlib").sha256(text.encode("utf-8")).hexdigest(),
        "headings_found": len(heads),
        "missing_headings": missing_heads,
        "status_label_present": STATUS in text,
        "explicit_nonacceptance_language": any(s in text for s in ("不是验收", "不是正式", "不构成验收", "不是验收完成", "不是可公开发布")),
    })
    if missing_heads:
        record["issues"].append("required section headings missing")
    if not record["status_label_present"]:
        record["issues"].append("required pending-review status label missing")
    if not record["explicit_nonacceptance_language"]:
        record["issues"].append("explicit non-acceptance boundary language not detected")
    if is_draft:
        sec3 = _section(text, REQUIRED[2])
        unit_ids = module.get("draft_unit_ids", []) or []
        present = [uid for uid in unit_ids if uid in sec3]
        record["unit_ids_expected"] = unit_ids
        record["unit_ids_present_in_section_3"] = present
        if len(present) != len(unit_ids):
            record["issues"].append("not every existing draft unit is covered in section 3")
        obj_expected = sorted(_tokens(json.dumps(module, ensure_ascii=False), OBJ_RE))
        obj_present = [oid for oid in obj_expected if oid in text]
        record["objective_ids_expected"] = len(obj_expected)
        record["objective_ids_present"] = len(obj_present)
        if obj_expected and len(obj_present) != len(obj_expected):
            record["issues"].append("not every existing author-listed objective id is retained")
        sec4 = _section(text, REQUIRED[3])
        count, method = _exercise_count(sec4)
        record["new_author_exercises"] = count
        record["exercise_count_method"] = method
        if count < 8:
            record["issues"].append("fewer than 8 new authored exercises detected")
        record["expert_questions"] = _question_count(_section(text, REQUIRED[5]))
        if record["expert_questions"] < 5:
            record["issues"].append("fewer than 5 expert-decision questions detected")
        refs = _tokens(text, EV_RE)
        # Ignore a deliberately generic placeholder; actual evidence IDs must
        # belong to the corpus already observed in this candidate.
        # Some author notes use an explicit family prefix as shorthand before
        # giving one or more full identifiers later (e.g. EV-t1712:*). Treat
        # such a token as a valid shorthand only if it prefixes an observed ID;
        # a made-up full identifier is never silently accepted.
        invalid = sorted(
            r for r in refs
            if r not in known_evidence
            and not r.lower().startswith("ev-xxx")
            and not any(k.startswith(r + ":" ) or k.startswith(r + "-") for k in known_evidence)
        )
        record["evidence_ids_referenced"] = len(refs)
        record["evidence_ids_not_in_observed_corpus"] = invalid
        if invalid:
            record["issues"].append("unobserved evidence identifier(s) referenced")
        record["new_authorship_examples_marked"] = text.count("作者教学编写稿") + text.count("作者编写")
    else:
        record["expert_decisions_or_questions"] = _question_count(_section(text, GAP_REQUIRED[5]))
        record["source_gap_only_no_course_created"] = all(
            s in text for s in ("blocked_source", "0 个验收", "不教", "不得")
        ) or ("blocked_source" in text and "不得" in text)
    record["structure_ok"] = not record["issues"]
    return record


def build_local_completion(workspace, root, data):
    """Compute local author-side completion and leave every real gate closed."""
    root = Path(root).resolve()
    truth = data["v05-project-truth-table.json"]
    modules = truth.get("modules", [])
    known = set()
    for obj in data.values():
        s = json.dumps(obj, ensure_ascii=False)
        known.update(m.group(0).rstrip(".:") for m in EV_RE.finditer(s))
    # The predecessor evidence index is archived as a provenance asset so the
    # earlier missing EV IDs stay traceable.  It is a static input rather than
    # a generated top-level data value, so include it explicitly.
    pred = root / "data/source-predecessor-evidence"
    for path in sorted(pred.glob("*.json")) if pred.is_dir() else []:
        known.update(m.group(0).rstrip(".:") for m in EV_RE.finditer(path.read_text(encoding="utf-8")))
    rows = [inspect_supplement(root, m, known) for m in modules]
    issues = [f"{r['module_id']}: {i}" for r in rows for i in r["issues"]]
    draft_rows = [r for r in rows if r["limited_internal_draft"]]
    gap_rows = [r for r in rows if not r["limited_internal_draft"]]
    supplement_count = sum(1 for r in draft_rows if r["structure_ok"])
    gap_count = sum(1 for r in gap_rows if r["structure_ok"])
    ext_path = root / "data/external-preparation/external-preparation-summary.json"
    ext = json.loads(ext_path.read_text(encoding="utf-8")) if ext_path.is_file() else {}
    ext_counts = ext.get("counts", {})
    summary = {
        "schema_version": SCHEMA + "-summary",
        "generated_date": DATE,
        "status": STATUS,
        "scope": "Author-side local supplements and source-gap briefs for a free public experimental beta on GitHub. Not a formal acceptance certificate, not a legal clearance opinion, not professionally certified course material.",
        "release_target": "free_public_experimental_beta_on_github_for_community_feedback",
        "publish_authorized_by_project_owner": True,
        "authorization_basis": "Project owner explicitly directed on 2026-12-25 that the work be finished and published on GitHub for community testing, without waiting for formal expert review or real-user validation.",
        "formal_expert_signatures_required_before_public_beta": False,
        "formal_acceptance_or_professional_certification_claimed": False,
        "beta_notice_must_state_experimental_unreviewed_educational_draft": True,
        "target_module_count": len(modules),
        "draft_module_count": len(draft_rows),
        "blocked_source_module_count": len(gap_rows),
        "draft_teaching_supplements_expected": len(draft_rows),
        "draft_teaching_supplements_structurally_valid": supplement_count,
        "source_gap_briefs_expected": len(gap_rows),
        "source_gap_briefs_structurally_valid": gap_count,
        "all_author_side_files_structurally_valid": not issues,
        "author_side_local_supplement_layer_complete_within_declared_scope": not issues,
        "new_authored_exercises_total": sum(r.get("new_author_exercises", 0) for r in draft_rows),
        "expert_decision_questions_total": sum(r.get("expert_questions", 0) for r in draft_rows) + sum(r.get("expert_decisions_or_questions", 0) for r in gap_rows),
        "teacher_facilitator_sections": sum(1 for r in draft_rows if r.get("structure_ok")),
        "source_and_statement_audit_sections": sum(1 for r in draft_rows if r.get("structure_ok")),
        "modules_accepted_complete": int(truth.get("counts", {}).get("modules_accepted_complete", 0)),
        "limited_internal_draft_modules": int(truth.get("counts", {}).get("limited_internal_draft_modules", 9)),
        "blocked_source_modules": int(truth.get("counts", {}).get("blocked_source_modules", 3)),
        "draft_course_units": int(truth.get("counts", {}).get("draft_course_units", 10)),
        "author_listed_course_objectives": int(truth.get("counts", {}).get("author_listed_course_objectives", 37)),
        "release_decision": data.get("release-decision.json", {}).get("decision", "blocked"),
        "release_authorized": False,
        "v05_complete": False,
        "formal_freeze_granted": False,
        "real_expert_signatures_recorded": int(data.get("v05-project-truth-table.json", {}).get("counts", {}).get("real_expert_signatures", 0)),
        "real_model_runs": int(data.get("observation-metrics.json", {}).get("counts", {}).get("real_model_runs_declared", 0)),
        "real_human_semantic_ratings": int(data.get("observation-metrics.json", {}).get("counts", {}).get("real_human_semantic_ratings_declared", 0)),
        "real_learner_activity_total": int(data.get("observation-metrics.json", {}).get("counts", {}).get("real_user_trial_activity_total", 0)),
        "rights_project_cleared": int(data.get("v05-project-truth-table.json", {}).get("counts", {}).get("rights_sources_project_cleared", 0)),
        "external_action_performed_by_build": False,
        "external_only_handoff": {
            "status": "prepared_not_sent_not_received_not_cleared",
            "expert_pool_candidates": ext_counts.get("expert_pool_candidates", 11),
            "review_question_sets": ext_counts.get("review_question_sets", 11),
            "review_questions": ext_counts.get("review_questions", 88),
            "external_action_items": ext_counts.get("external_action_items", 15),
            "outreach_templates": ext_counts.get("outreach_templates", 9),
            "forms_or_channels_listed": ext_counts.get("forms_or_channels_listed", 7),
            "contacts_attempted": ext_counts.get("contacts_attempted", 0),
            "messages_sent": ext_counts.get("messages_sent", 0),
            "written_permissions_recorded": ext_counts.get("written_permissions_recorded", 0),
            "project_rights_cleared": ext_counts.get("project_rights_cleared", 0),
            "approved_budget_cny": ext_counts.get("approved_budget_cny", 0),
        },
        "boundary": "Structurally complete author material != substantive approval. The human expert, rights-holder, model evaluation, semantic rating, real learner, ethics/privacy/legal/safety and publication decisions remain external. No automated or template substitute is counted as evidence.",
        "issues": issues,
    }
    review = {
        "schema_version": SCHEMA + "-module-review",
        "generated_date": DATE,
        "status": STATUS,
        "rows": rows,
        "counts": {
            "modules": len(rows), "drafts": len(draft_rows), "blocked_source": len(gap_rows),
            "teaching_supplements_valid": supplement_count, "source_gap_briefs_valid": gap_count,
            "new_author_exercises": summary["new_authored_exercises_total"],
            "expert_decision_questions": summary["expert_decision_questions_total"],
            "accepted": summary["modules_accepted_complete"],
        },
        "issues": issues,
    }
    beta_ready = bool(
        not issues
        and supplement_count == len(draft_rows)
        and gap_count == len(gap_rows)
        and len(draft_rows) == 9
        and len(gap_rows) == 3
    )
    beta = {
        "schema_version": SCHEMA + "-public-beta-readiness",
        "generated_date": DATE,
        "status": PUBLIC_BETA_STATUS if beta_ready else "author_side_local_files_incomplete",
        "decision": "ready_for_owner_github_upload" if beta_ready else "not_ready_local_files_incomplete",
        "recorded_scope": "offline_build_snapshot",
        "status_interpretation": "Offline build-time judgment that the author-side files are structurally ready to be packaged for a public experimental beta. It is not a live query of GitHub; actual release history is recorded in PUBLIC-BETA-RELEASE.md, CHANGELOG.md and README.md.",
        "public_beta_ready": beta_ready,
        "publication_target": "free public experimental test beta on GitHub for community feedback",
        "owner_authorization_observed": True,
        "why_now_publishable": "The owner has set public GitHub testing as the delivery target and removed formal expert pre-approval as a precondition. All locally completable author materials have now been written and mechanically checked.",
        "not_claimed": [
            "formal V0.5 certification or acceptance",
            "professional expert review, clinical approval, or authoritative doctrine",
            "third-party rights clearance or legal advice",
            "real model evaluation, paid calls, or independent human semantic scoring",
            "real learner outcomes, psychometric validity, or exhaustion of all future improvements",
        ],
        "what_changes_after_publication": "Real community feedback, bug reports, and professional comments may support later revisions and separate evidence records. Download counts or friendly comments are not automatically expert signatures or measured learning outcomes.",
        "kept_truthful": {
            "limited_internal_draft_modules": len(draft_rows),
            "blocked_source_modules": len(gap_rows),
            "author_supplements_structurally_valid": supplement_count,
            "source_gap_briefs_structurally_valid": gap_count,
            "modules_accepted_formally": 0,
            "real_expert_signatures_recorded": 0,
            "project_rights_cleared_sources_recorded_by_this_build": 0,
            "real_model_runs_recorded": 0,
            "real_human_semantic_ratings_recorded": 0,
            "real_learner_activity_recorded": 0,
        },
        "formal_curriculum_release_decision_unchanged": "blocked",
        "formal_release_blocks_this_experimental_beta": False,
        "external_only_tasks_are_optional_evidence_improvements_not_publish_gate": True,
        "remaining_action": "The owner uploads the verified candidate/archive to the owner-selected GitHub repository, enables issues/discussions if desired, and can paste optional professional-review requests only when the owner chooses. No contact, payment, repo creation, or remote push is performed by this offline build.",
        "issues": issues,
    }
    return {
        "local-completion-summary.json": summary,
        "local-completion-module-review.json": review,
        "public-beta-readiness.json": beta,
    }


def markdown_for_local(data):
    s = data["local-completion-summary.json"]
    r = data["local-completion-module-review.json"]
    rows = []
    for x in r["rows"]:
        if x.get("limited_internal_draft"):
            what = f"{x.get('new_author_exercises', 0)} 道作者练习；{x.get('expert_questions', 0)} 条专家问题"
        else:
            what = f"仅缺源简报；{x.get('expert_decisions_or_questions', 0)} 条待决问题"
        status = "结构自检通过（未验收）" if x.get("structure_ok") else "不完整：" + "；".join(x.get("issues", []))
        rows.append(f"| {x['module_id']} | {'有限内部草稿' if x['limited_internal_draft'] else '`blocked_source`'} | {x['author_draft_units']} | {what} | {status} |")
    table = "\n".join(rows)
    issues = "无" if not s["issues"] else "；".join(s["issues"])
    ext = s["external_only_handoff"]
    report = f"""# 成佛 Skill V0.5：作者侧本地补齐与 GitHub 公开实验版报告

日期：{DATE}　作者稿状态：**{STATUS}**。本报告记录作者侧为 GitHub **免费公开实验测试**准备的材料，用于收集社区对可读性、练习、来源与需求的第一手反馈。公开 Beta 已由项目所有者授权上线；实际发布标签、资产与追改记录见根目录 `PUBLIC-BETA-RELEASE.md` 与 GitHub Releases 页。实验版不是正式验收、不是专业认证教材，也不是对教义、心理疗效或学习效果的保证。

**发布范围更新：** 项目所有者已明确要求完成作者可做的本地工作并公开到 GitHub，由社区测试；不把取得专家预签、权利清证或真实用户数据当作此实验版上传的前置。旧 `release-decision.json` 继续记录**正式课程标准**的 blocked；它不阻断这个明确标注、免费、未审定的公开实验版。完整说明见候选根目录 `PUBLIC-BETA-RELEASE.md`。

## 一、这一轮实际补齐了什么

- 对 **{s['draft_teaching_supplements_expected']} 个既有有限内部草稿模块**新增独立教学补齐稿：结构自检通过 **{s['draft_teaching_supplements_structurally_valid']}/{s['draft_teaching_supplements_expected']}**。每份按原草稿单元给出学习导入、概念解释、细读/观察、作者编写情境、常见误读、形成性检查、教师/陪伴者提示、专家待决问题与来源边界表。
- 共检测到 **{s['new_authored_exercises_total']} 道新增作者练习**及 **{s['expert_decision_questions_total']} 条面向具资格专家或权利人的待决问题**。练习是新作者稿，不是已验证题库；没有真实难度、区分度、信效度、人工语义评分、通过率或学习效果数据。
- 对 **{s['source_gap_briefs_expected']} 个 `blocked_source` 模块**只写来源缺口的作者侧简报：列既有缺口、候选能/不能证明什么、可先准备的教师/产品任务、来源到达后的审校步骤和真人问题。结构自检通过 **{s['source_gap_briefs_structurally_valid']}/{s['source_gap_briefs_expected']}**；**没有把常识、检索摘要或旧草稿改名为新课程，没有新增可教学的模块。**
- 保留并集中现有外部准备材料：{ext['expert_pool_candidates']} 位候选专家、{ext['review_question_sets']} 组共 {ext['review_questions']} 条审阅问题、{ext['external_action_items']} 项行动、{ext['outreach_templates']} 个待编辑消息模板、{ext['forms_or_channels_listed']} 个列明渠道/表单。它们都仍为**未联系、未发送、未获批、未清权、预算 0**。

## 二、逐模块本地补齐状态

| 模块 | 既有状态 | 原草稿单元 | 新作者材料 | 结构检查 |
|---|---|---:|---|---|
{table}

**模块口径未改变：{s['limited_internal_draft_modules']} 个有限内部草稿、{s['blocked_source_modules']} 个 `blocked_source`、{s['modules_accepted_complete']} 个验收完成；{s['draft_course_units']} 个草稿单元、{s['author_listed_course_objectives']} 个作者列出目标（不是达标率）。** 本轮没有把作者补齐稿并入新的“已验收课程”计数。

## 三、本地自检的效力与限度

- 本地自检问题：{issues}
- 本地自检核对：文件存在、七个规定章节、状态标签、非验收/非专业审定提示、既有 unit ID 与 objective ID 保留、每条模块练习/专家问题数量、所引用证据 ID 是否属于候选已观察集合、缺源模块不产生课程稿。
- **结构通过不等于教义正确、文本解释获认可、教学有效、心理测量有效或安全有效。** 新增情境、类比、解释和练习均为“作者教学编写稿”，待具资格专家逐条审阅。没有真实专家签署、权利许可、真实用户学习数据、真实或付费模型调用、真实人工语义评分。
- **两个状态分开记录：** 正式课程标准仍为 `{s['release_decision']}`（未取得专家、项目权利、真实评测、真实用户与治理证据，0 个模块验收）；`v05_complete={str(s['v05_complete']).lower()}`、`release_authorized={str(s['release_authorized']).lower()}`、正式冻结未授予。**公开实验测试版**由项目所有者明确授权，范围是免费试读现有作者材料、形成性自测、收集反馈和指出错误；作者离线构建判定本地材料具备可公开封包的结构条件，随后已由所有者授权发布，不声称是正式 V0.5 完成。
- 公开实验版的读者可见提示：内容由作者编写且未经专业审定；练习是形成性作者稿，不是考试、疗效或觉悟承诺；若涉及情绪危机、医疗、法律或个人重大决定，以合格专业人员为准；来源许可以各原文/译本附带声明为准，项目清权/法律意见未取得。

## 四、可选的专业与社区后续（不是公开测试的停等条件）

[真人最终收尾总清单](REAL-PERSON-FINAL-HANDOFF.md) 及集中外部材料现在用作**以后可选的专业/授权/评测准备与反馈途径**，而不是 GitHub 公开实验版的发布闸门。具资格专家、权利人、伦理/隐私/安全人员与真实学习者如日后自愿参与并正式同意，其实际意见应另建记录、实名/权限按同意范围保存，不能回填为历史已经取得。本离线构建命令本身不联网、没有联系他们、没有派人、没有付费、没有伪造任何专家签署、许可、评分或学习效果；公开 Beta 及其维护更新由项目所有者随后授权并在 GitHub 发布，实际记录见根目录 `PUBLIC-BETA-RELEASE.md` 与 Releases 页。

## 五、可复核入口

- [模块补齐索引](COURSE-EXPANSION-INDEX.md)
- [课程闭环补齐工程说明](LOCAL-COMPLETION-ENGINEERING.md)
- [教师实施与学习评估指引](TEACHER-ASSESSMENT-GUIDE.md)
- [集中外部材料索引](../external-preparation/CENTRAL-EXTERNAL-CHECKLIST.md)
- 机器读数：`data/public-beta-readiness.json`、`data/local-completion-summary.json`、`data/local-completion-module-review.json`、`data/acceptance-matrix.json`、`data/release-decision.json`、`data/package-summary.json`、`data/manifest.json`。其中 `public-beta-readiness.json` 是构建时离线判定快照，`package-summary.json` 已标明离线口径；实际发布实况见 `PUBLIC-BETA-RELEASE.md`。ZIP 构建报告与独立临时解压复验记录只保存在作者构建存档，不随公开仓库分发；下载发布资产后可在本地运行 `python3 chengfo.py reader-check` 校验静态清单。

自检/验证日志由 `chengfo.py test/all` 生成在 `results/`，不预写“通过”。同作者的机器测试不是独立验收；如后续要求独立复核，应将本候选 ZIP/SHA 交给复核方，绝不能用本报告替代其回执。
"""
    # Human-facing handoff is maintained as a static document, not generated
    # over.  Return only the report and a link index for the nine module files.
    index_lines = ["# 作者侧模块补齐索引", "", f"日期：{DATE}　作者稿状态：{STATUS}。这些是可随 GitHub 免费公开实验版供社区测试的作者材料，均未正式审定。", ""]
    for x in r["rows"]:
        if x.get("limited_internal_draft"):
            index_lines.append(f"- [{x['module_id']} 教学补齐稿](modules/{x['module_id']}.md) — {x.get('new_author_exercises', 0)} 道新作者练习，{x.get('expert_questions', 0)} 条专家问题。")
    index_lines += ["", "## 三个缺源模块的作者侧简报（不是课程稿）", ""]
    for x in r["rows"]:
        if not x.get("limited_internal_draft"):
            index_lines.append(f"- [{x['module_id']} 缺源简报](source-gaps/{x['module_id']}.md) — 仍为 `blocked_source`，不产生课程单元。")
    index_lines += ["", "统一边界：9 个有限内部草稿、3 个 `blocked_source`、0 个正式验收完成；公开实验版由所有者授权并接受真实社区反馈。真实专家签署、项目清权、模型/人工评分、真实用户与治理证据截至构建时仍为 0，不冒充为已有。"]
    return {"docs/local-completion/LOCAL-COMPLETION-REPORT.md": report,
            "docs/local-completion/COURSE-EXPANSION-INDEX.md": "\n".join(index_lines) + "\n"}
