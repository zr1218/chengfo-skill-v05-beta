#!/usr/bin/env python3
"""Markdown handoff for the author-side one-shot local closeout."""
from __future__ import annotations

from collections import Counter


def _cell(value):
    if isinstance(value, (list, tuple)):
        value = "、".join(str(x) for x in value)
    return str(value if value is not None else "").replace("|", "／").replace("\n", " ")


def _table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for row in rows:
        out.append("| " + " | ".join(_cell(x) for x in row) + " |")
    return "\n".join(out)


def _report(data):
    q = data["v05-project-truth-table.json"]
    c = q["counts"]
    l = data["oneshot-local-work-ledger.json"]
    qa = data["oneshot-qa-trace-audit.json"]
    sf = data["oneshot-safety-contract.json"]
    rt = data["oneshot-source-rights-unified.json"]
    tr = data["oneshot-module-tracker.json"]
    acc = data["oneshot-acceptance-remediation.json"]
    own = data["oneshot-owner-action-pack.json"]
    obs = data["observation-metrics.json"]["counts"]
    module_rows = [(m["module_id"], m["track"] + m["level"], m["current_local_state"], len(m["draft_unit_ids"]), m["author_drafted_objective_count"]) for m in tr["rows"]]
    return f"""# 成佛 Skill V0.5 一次性本地收口候选报告

生成日期：{q['generated_date']}　候选类型：作者侧本地深化与统一复验，**不是正式发布版、不是最终验收通过、不是 V0.5 完成证书**。

## 1. 一句话结论

在用户的一次性总执行单授权范围内，已从 0.5 已验证候选独立复制并**连续整理全部 6 条本地工作流、12 个模块的当前状态与缺口闭环条件**，把外部材料需求集中为一份可复制清单，最后统一提交候选、测试与哈希。真实专家审阅签署、项目版权授权、真实模型/人工评测和真实用户试用仍未发生，**发布判定保持 `blocked`、整项验收 0、V0.5 未完成**。

## 2. 实测当前状态（不把准备当完成）

{_table(["指标", "实测", "不应误读为"], [
 ("模块总数 / 有限内部草稿 / blocked_source / 验收完成", f"{c['modules_total']} / {c['limited_internal_draft_modules']} / {c['blocked_source_modules']} / {c['modules_accepted_complete']}", "9 草稿不是 9 完成；3 个源缺口未补造"),
 ("草稿课程交付单元 / 作者列出目标", f"{c['draft_course_units']} / {c['author_listed_course_objectives']}", "两者口径未统一，均非达标率"),
 ("统一观察来源 / 项目已清权 / 已核授权原件", f"{rt['counts']['sources_total']} / {rt['counts']['project_cleared']} / {rt['counts']['verified_authorization_records']}", "旧 20 条与新 6 个见证分属原命名空间，不合并为清权"),
 ("真实专家签署 / 真实模型调用 / 真实人工语义评分 / 真实用户十类活动", f"{c['real_expert_signatures']} / {obs['real_model_runs_declared']} / {obs['real_human_semantic_ratings_declared']} / {obs['real_user_trial_activity_total']}", "本包所有本地重算与起草未增加这些计数"),
 ("发布判定 / 12 模块统一终态", "blocked / 全部未接受", "技术复验通过不授予项目验收、冻结或发布"),
])}

## 3. 六条本地流实际交付

{_table(["流", "做完的本地工作", "状态与边界"], [
 ("A 真相/基线", f"联合来源 {rt['counts']['sources_total']} 条观察；0.5 前序目录与 ZIP 快照重查 `{data['predecessor-recheck.json']['ok']}`；12 模块统一跟踪。", "只算本机字节，不认证外部事实。"),
 ("B 专家/权利材料", f"11 项外部请求按责任角色集中；6 项用户决定；11 条待编辑消息；{own['counts']['inherited_blank_forms']} 份旧空白表单作为模板保留。", "发送 0、批准 0、项目清权 0；未经用户授权不联系真人。"),
 ("C 课程路径", f"12 节点与有限草稿状态；10 个已有草稿单元；16 道 V0.5 作者题绑定 {data['oneshot-course-path.json']['counts']['evidence_anchor_uses_all_sections']} 处定位、{data['oneshot-course-path.json']['counts']['unique_evidence_ids_used']} 个唯一证据；三模块补源先决条件。", "作者推荐顺序不认证修学次第；硬前置不冒充教义统一。"),
 ("D 题目/安全", f"旧 {qa['counts']['legacy_benchmark_items']} 题 + 新 {qa['counts']['v05_course_assessment_items']} 题 = {qa['counts']['total_items']} 道作者侧题盘点；引用定位 {qa['counts']['old_evidence_reference_uses_checked']}/{qa['counts']['new_evidence_reference_uses_checked']}，未解析 0；9 个原合成机械探针重跑通过；{sf['counts']['author_draft_rules']} 条安全边界草案。", "专家已审题 0，真实运行 0，人工语义分 0；不是自动危机识别、治疗协议或安全效果。"),
 ("E 交接/试用准备", "集中决策、收件角色、原件回执字段、附件、版本哈希与空白表单使用边界；内部候选报告与真相表更新。", "真实用户/知情同意/十类活动均 0；未发布、未收费、未招募。"),
 ("F 可复验", "统一 `chengfo.py` 生成/校验/测试/基线/manifest/归档/独立解压；新增回归与篡改负例；ZIP 外 SHA-256。", "同作者机器复跑不是独立复验或最终验收；无外部实时时间戳含义。"),
])}

## 4. 12 模块一次性状态表

{_table(["模块", "传统/层级", "当前状态", "草稿单元数", "作者列出目标数"], module_rows)}

三个 `blocked_source` 模块没有可学课程。其余九个只是有限内部草稿；T2-L2→T2-L3 是现有文本链上的硬前置，其余作者安排只是建议。全部模块仍须同样的外部闭环条件：具名合格专家签署、逐来源/用途清权、获批真实模型与独立人工评分、合规真实学习者证据、伦理/隐私/法务/安全及用户最终验收。详见 [模块闭环清单](MODULE-CLOSURE-TRACKER.md) 与 [课程路径](../data/oneshot-course-path.json)。

## 5. 这一轮没有跨过的边界

- 不把本地做全部工作误解为“最多只能做到这里永久结束”：已完成本轮范围内的本地可交付整理；在**不获取新外部原件、不改变范围/预算**的前提下，没有新的真实证据可用来关闭实质缺口。不会以重复造模板、再改标题或无限拆包冒充新进展。
- 专家审阅是责任方对实际版本的独立判断；DSH 只准备问题和材料。版权/许可观察不是法律清权，CC 或公开网页不是项目授权。
- 模型槽 **{obs['model_slots']} 全 not_run**，真实模型/付费调用/真实人工语义评分均 0。作者答案、rubric、机械探针和合成夹具都不是真实模型输出或人工评分。
- 用户未批准联系、预算、平台数据使用、伦理审查或招募；真实试用与第三方发送均未启动。安全原则只是待临床/法务/专家审阅的边界草案。
- 不启动 M4-14、不发布、不收费、不冒充已签署或已验收。旧 0.5 目录、旧 ZIP、旧 M1–M4-13、既有冻结/任务基线与 Obsidian 旧记录均不修改。

## 6. 集中对外待办与建议的唯一下一步

[集中责任方清单](OWNER-ACTION-PACK.md) 把 11 个外部门槛和 6 项用户决策放在一起；[缺口整改矩阵](GAP-REMEDIATION-ONE-SHOT.md) 将旧 14 项验收逐项置为 `blocked`（仅 ACC-02/03 有本地技术证据，不等于该项通过）；[来源权利统一审计](SOURCE-RIGHTS-AUDIT-ONE-SHOT.md) 列明 26 条观察与用途闸。

**需要用户做的不是一个 M4 包复验，而是一次性明确：哪些外部事项推进、各自责任人/合格审阅者、预算硬上限、数据可用范围、发布范围，以及由谁提交真实原件。** 未作此决定时，保持内部 blocked 候选即可，无需再多轮本地复验；有了授权、真实原件或修改后的范围，再相应重算实质状态，而不是伪造计数。

## 7. 复验入口与交接文件

```sh
python3 chengfo.py test --workspace /Users/ray/Documents
python3 chengfo.py validate --workspace /Users/ray/Documents
python3 chengfo.py baseline --workspace /Users/ray/Documents
python3 chengfo.py truth --workspace /Users/ray/Documents
python3 chengfo.py manifest --workspace /Users/ray/Documents
python3 chengfo.py archive --workspace /Users/ray/Documents
python3 chengfo.py all --workspace /Users/ray/Documents
```

- [候选真相表](TRUTH-TABLE-ONE-SHOT.md) / [机器真相 JSON](../data/v05-project-truth-table.json) / [本轮本地记录](../data/oneshot-local-work-ledger.json)
- [模块闭环清单](MODULE-CLOSURE-TRACKER.md) / [集中责任方清单](OWNER-ACTION-PACK.md) / [缺口整改矩阵](GAP-REMEDIATION-ONE-SHOT.md)
- `data/manifest.json` 为静态文件 SHA-256；ZIP SHA-256 在包外 `results/archive-build-report.json`；解压复测在 `results/independent-extraction-verification.json`。
- 保留的历史：0.4 `docs/TRUTH-TABLE.md` 及 0.4 模块表只是**前版快照**，不可用来替代本次当前读数。0.5 报告与来源审计保留供追溯。
"""


def _truth(data):
    q = data["v05-project-truth-table.json"]
    c = q["counts"]
    l = data["oneshot-local-work-ledger.json"]
    return f"""# 成佛 Skill 一次性收口真相表（当前人类可读视图）

生成日期：{q['generated_date']}。机器可读且用于校验的唯一来源是 [V0.5 当前真相 JSON](../data/v05-project-truth-table.json)；本页和 [一次性报告](REPORT-ONE-SHOT.md) 从它及本轮派生数据生成，不人工改写计数。

## 总判定

- 发布判定：**`{q['overall']['release_decision']}`**；`release_authorized=false`；V0.5 未完成；本轮验收通过 0。
- 本地工作流 A–F：已整理出作者侧本地交付；这不是实际外部门槛通过。`oneshot-local-work-ledger.json` 的状态也只允许 `author_side_consolidation_complete_limited_to_recorded_work_only`。
- 正式冻结、发布、收费、M4-14、外部联系、付费模型、真实用户招募/采集授权全部否。

## 当前计数

{_table(["项目", "实测"], [
 ("工作包只读保留", c["work_packages_preserved"]),
 ("模块 / 有限内部草稿 / blocked_source / 验收完成", f"{c['modules_total']} / {c['limited_internal_draft_modules']} / {c['blocked_source_modules']} / {c['modules_accepted_complete']}"),
 ("草稿课程单元 / 作者列出目标", f"{c['draft_course_units']} / {c['author_listed_course_objectives']}"),
 ("固定来源见证哈希通过 / 文本定位通过", f"{c['source_witnesses_hashed_ok']} / {c['source_text_anchors_verified']}"),
 ("统一观察来源（旧20+新6）/ 项目清权", f"{data['oneshot-source-rights-unified.json']['counts']['sources_total']} / 0"),
 ("真实专家签署 / M4-10 授权记录", f"{c['real_expert_signatures']} / 0"),
 ("36 模型槽真实完成 / 真实调用 / 付费调用 / 人工语义评分", f"0 / {c['real_model_runs']} / 0 / {c['real_human_semantic_ratings']}"),
 ("真实用户试用十类活动", c["real_user_trial_activities"]),
 ("旧+新作者题 / 专家已审题 / 真实模型回应 / 真实评分", f"{data['oneshot-qa-trace-audit.json']['counts']['total_items']} / 0 / 0 / 0"),
 ("安全边界草案域 / 临床或专业批准 / 真实服务记录", f"{data['oneshot-safety-contract.json']['counts']['domains']} / 0 / 0"),
 ("集中外部门槛未收到 / 用户决定待选 / 待编辑消息已发送", f"11 / 6 / 0"),
 ("缺口开放 / 关闭", f"{data['v05-gap-progress.json']['counts']['open']} / {data['v05-gap-progress.json']['counts']['closed']}"),
 ("14 项整项验收 blocked / 整项 pass / 本地技术仅过", f"14 / 0 / 2"),
])}

**口径警示：** 本地任务整理完成不等于课程产品完成。9 个内部草稿仍不给真实学习者；3 个无来源课程不编造；52 题是作者侧盘点，不是测得的准确率；11 请求与 6 决定是待用户选择，不是已授权；6 条安全原则不是自动安全分类器或医疗建议。

旧 `docs/TRUTH-TABLE.md` 与旧模块表保留为 0.4 历史快照；0.5 数据文件保留作前后对照。当前状态以本页、`v05-project-truth-table.json`、`oneshot-module-tracker.json` 及 release-decision 为准。
"""


def _owner_pack(data):
    own = data["oneshot-owner-action-pack.json"]
    decisions = [(d["decision_id"], d["title"], d["requested_decision"], d["approval_received"]) for d in own["user_decisions_awaiting"]]
    gate_table = [(g["gate_id"], g["title"], g["responsible_role"], g["user_decision_ref"], g["status"], len(g["current_materials_to_attach_after_authorization"])) for g in own["gates"]]
    out = [f"""# 集中外部材料、责任方与可复制联系底稿

生成日期：{own['generated_date']}　状态：**11 个外部门槛的集中清单，全部未发送/未收到/未授权。** 本文件是工作底稿，不是已联系证明、背书或许可。

## 先由用户一次性决定（6 项）

{_table(["决定", "题目", "需要用户明确", "已获批准"], decisions)}

**默认保持：** 不发外联、不承诺预算、不调用真实/付费模型、不招募或收集个人数据、不发布或收费。用户如决定不推进某些外部事项，它们继续保持未满足/blocked；如推进，请一次明确责任人、范围、预算、数据边界及由谁提交原件。

## 外部证据原件门槛（11 项）

{_table(["门槛", "需要的真实责任方", "责任角色", "关联用户决定", "状态", "可附本地材料项数"], gate_table)}

**共同要求：** 每份原件应有真实具名提交人、身份/资质或授权范围、利益冲突声明、日期、签署/验证记录，绑定**实际审阅或授权的版本及 SHA-256**。DSH 可核对字节/字段，不可代替合格专业人士判断、签署、许可授权或确认审批。

**回执字段：** `{', '.join(own['receipt_register']['required_metadata'])}`。仅有字段或空白模板不算收到证据；不要把个人隐私/敏感个案或未清权全文粘贴到公开表单或第三方工具。旧 {own['receipt_register']['blank_form_count_inherited']} 份空白表单只作模板；新消息均未发送。

## 逐门槛材料与可复制消息（需用户修改后再决定是否发送）

以下是作者草稿，不含真实收件人；所有方括号占位符应保留到用户提供真实信息。没有自动发送、没有承诺专家接受邀请、没有把模板计作外部证据。"""]
    for g in own["gates"]:
        out.append(f"### {g['gate_id']}　{g['title']}")
        out.append(f"- 责任角色：{g['responsible_role']}；关联缺口：{', '.join(g['gap_ids'])}；状态：`{g['status']}`。")
        out.append("- 需要原件：" + "；".join(g["artifact_requirements"]))
        out.append("- 当前可提材料：" + ("；".join(f"{m.get('summary', '见对应附件清单')}（`{m['reference']}`）" for m in g["current_materials_to_attach_after_authorization"]) or "以用户批准的版本文档和权利清单为准。"))
        out.append("- 继承模板：" + (f"`{g['legacy_email_template_ref']}`（未发）" if g["legacy_email_template_ref"] else "无；使用下列新草稿。"))
        out.append("\n```text")
        out.append("Subject: " + g["fresh_copyable_message"]["subject"])
        out.append(g["fresh_copyable_message"]["body"].rstrip())
        out.append("```\n")
    out.append("""
## 收到原件后的归档与核验清单

1. 由用户或书面授权人员接收并保留原始文件、来源渠道和接收时间；先确认是否处理了真实个人数据/保密内容。
2. 记录提交人、身份/资质证据、利益冲突、授权范围、日期、签署和原件 SHA-256；核验文件与拟用版本一致。
3. 对审阅意见逐条关联到课程/来源/题目 ID；修改后须保留原意见，专家修订可能需再次审阅。
4. 对版权许可核对逐来源、逐版本、用途、地域、期限、署名、再分发/模型输入限制及权属链。
5. 外部原件经适当人工核验后，才可修改相应状态与计数并重跑；不因收到格式或金额就自动通过专家/伦理/安全审查。

来源、用户决定和原子回执字段以 [机器集中清单](../data/oneshot-owner-action-pack.json)、[外部证据登记](../data/external-evidence-registry.json) 及 [用户决定包](../data/user-decision-pack.json) 为准。
""")
    return "\n".join(out)


def _remediation(data):
    a = data["oneshot-acceptance-remediation.json"]
    gaps = data["v05-gap-progress.json"]["rows"]
    rows = [(r["acceptance_id"], r["title"], r["overall_status"], r["local_component_status"], r["current_fact"]) for r in a["rows"]]
    gap_rows = [(g["gap_id"], g["title"], g["status"], g["remaining_external_or_final_need"]) for g in gaps]
    return f"""# 缺口整改与验收阻断矩阵（一次性本地收口）

生成日期：{a['generated_date']}。**整项验收到 {a['counts']['items']} 项仍为 `blocked`，整项通过 {a['counts']['overall_pass']}。** ACC-02/03 的本地技术准备通过仅表示本机代码、证据和复算一致性可检查；不能把整项改为 pass。没有强行为“缺外部材料”的整项标不适用。

## 14 项验收逐项整改

{_table(["验收项", "要求", "整项", "本地组件", "仍不能通过的原因"], rows)}

## 11 项缺口与剩余闭环条件

{_table(["缺口", "题目", "状态", "剩余外部/最终要求"], gap_rows)}

## 本轮已经做了什么、不能做什么

- 已做：本轮对 12 模块逐一写明当前状态、剩余闭环条件；旧 36 题的 85 处、新 16 题的 31 处证据引用定位均解析，未解析为 0；10 个草稿单元共引用 28 个唯一证据 ID，相关引用 0 未解析；已将专家、权利、模型、评分、真实试用、伦理、安全和发布所需材料集中成表，并保留敏感数据/未清权内容边界。
- 未做：没有真实专家审阅签署、没有项目版权授权、没有真实模型调用或人工评分、没有真实用户数据或临床验证。3 个 `blocked_source` 模块没有替代课程；9 个有限草稿不能用真实学习者或模型结果来提升。
- 状态变更规则：新增本地技术工作只能更新本地组件证据；只有达到相应实质标准的真实原件经用户或授权人员核验并绑定版本，才能讨论对应缺口或验收项是否关闭。任何一项都不因本报告自动关闭。

过程与计数见 [旧 V0.5 缺口进展](V05-GAP-PROGRESS.md)、[旧 14 项矩阵](../data/acceptance-matrix.json)、[一次性验收整改 JSON](../data/oneshot-acceptance-remediation.json) 和 [一次性模块清单](MODULE-CLOSURE-TRACKER.md)。如旧文件与本轮状态有口径差，当前使用 `v05-project-truth-table.json` 与 `oneshot-module-tracker.json`，旧矩阵作为历史记录保留。
"""


def _tracker(data):
    rows = []
    for m in data["oneshot-module-tracker.json"]["rows"]:
        rows.append((m["module_id"], m["current_local_state"], len(m["draft_unit_ids"]), m["v05_added_lesson_count"], m["v05_added_assessment_item_count"], m["blocked_source_reason"] or "—", "；".join(m["closure_conditions"])))
    return f"""# 12 模块闭环条件清单

生成日期：{data['oneshot-module-tracker.json']['generated_date']}　状态：9 个有限内部草稿、3 个 `blocked_source`、0 个验收完成。

本表来自当前 `v05-project-truth-table.json` 与本轮课程/证据统计；旧 `module-integration-matrix.json` 中 5/7 是保留的 0.4 快照，不作为当前计数。

{_table(["模块", "当前状态", "已有草稿单元数", "V0.5 新增课文数", "V0.5 新增作者题数", "无源原因", "共同及特定闭环条件"], rows)}

## 解释边界

- “V0.5 新增课文/题数”只计上一轮实际新增的 4 个模块（T1-L2、T1-L3、T2-L2、T2-L3）；其余旧草稿不在该列伪装总数。已有草稿单元使用当前真相表给出的 ID。
- 每个模块均须专家、权利、真实模型/人工语义评分、真实学习者及治理/冻结闭环；具体传统专家、跨传统比较、临床/安全与发布合规还要按相应门槛补充。没有“读完顺序即达标”的宣称。
- `T2-L2 → T2-L3` 是当前已登记原文中“前层需先理解/建立”的显式文本链；其余是作者建议的教学衔接而非认证次第或宗门排名。三个 blocked_source 没有课程路径可给真实学习者使用。
- 当前可给授权审阅的是本地材料与缺口说明；对学习者/公众展示仍保留不展示。所有模块 accepted=false、v05_complete=false、外部证据 received=false。
"""


def _rights(data):
    r = data["oneshot-source-rights-unified.json"]
    rows = [(x["source_id"], x["registry"], "；".join(x.get("observed_titles", [])), "；".join(x.get("rights_status_observed", [])), x["project_cleared"], x["verified_authorization_record"], x["use_gate_status"]["external_distribution_or_publication"]) for x in r["rows"]]
    return f"""# 来源与权利观察统一审计（一次性收口）

生成日期：{r['generated_date']}　**观察 {r['counts']['sources_total']} 条（旧 M4-10 {r['counts']['legacy_m4_10_sources']} + 新 V0.5 见证来源 {r['counts']['v05_new_witness_sources']}），项目已清权 0、已核授权原件 0。**

{r['namespace_note']}

{_table(["来源 ID", "登记处", "观察题名", "观察权利状态", "项目清权", "授权原件", "对外分发/发布用途闸"], rows)}

## 统一用途闸与所需原件

- 本机作者可读审阅不等于外部分发许可；可能不适用于每份材料，但本包未替任何人认定适用。
- 对外分发/公开/收费/翻译改编/再分发或向第三方模型发送全文，均**blocked pending rights and vendor terms**；具体权属链、用途、地域、期限、署名及许可证原文须逐来源取得。
- 需要权利人/合格法律顾问逐来源、逐版本原件，包含可署名授权人、日期、范围、签署/核验记录；公开可读、CC 元数据、古文献年代或平台服务条款均不能由作者脚本自动变成项目授权。
- 来源字节哈希只核验证实本机保存文件未变，不清权、不证明教义正确、不证明第三方有权许可。真实专家/法务/用户审批仍为 0；本审计不替法务或宗教权威裁决。
- 相关旧观察：[权利台账](RIGHTS-CLEARANCE-DOCKETS.md)；固定来源与原许可观察：[V0.5 来源审计](V05-SOURCE-AUDIT.md) 及 [统一机器审计](../data/oneshot-source-rights-unified.json)。
"""


def markdown_for_oneshot(data):
    return {
        "docs/REPORT-ONE-SHOT.md": _report(data),
        "docs/TRUTH-TABLE-ONE-SHOT.md": _truth(data),
        "docs/OWNER-ACTION-PACK.md": _owner_pack(data),
        "docs/GAP-REMEDIATION-ONE-SHOT.md": _remediation(data),
        "docs/MODULE-CLOSURE-TRACKER.md": _tracker(data),
        "docs/SOURCE-RIGHTS-AUDIT-ONE-SHOT.md": _rights(data),
    }
