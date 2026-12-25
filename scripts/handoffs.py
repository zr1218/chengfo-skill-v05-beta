#!/usr/bin/env python3
"""Open gaps, external-only handoffs, copyable drafts and blank-form checklist."""
from __future__ import annotations

import json
from pathlib import Path

from common import read_json, sha256_file
from metadata import DATE, build_observation_metrics


def gap_register(workspace):
    obs = build_observation_metrics(workspace)
    gaps = [
        ("GAP-01", "课程覆盖与可学习成品不足", ["E-COVERAGE"], "12 模块仅 5 个有限内部草稿（6 单元、25 个作者列出目标），7 个 blocked_source，0 个验收完成。",
         "没有可发布的全路径课程；作者列出目标数与达标率不可混同。",
         "完成 12 模块可审阅课程、目标—练习—评价—证据的可追溯映射，并另行实质审学；不是补空索引。",
         "项目内容团队补写；合格教师与真专家审阅；用户确认范围。"),
        ("GAP-02", "来源缺口、版本差异与教义核对未完成", ["PLAN", "REG", "REVIEW-T1", "REVIEW-T2", "REVIEW-T3", "REVIEW-T4"], "M4-4 有 8 项开放检索/来源请求；T1-L2/L3、T2-L2/L3、T3-L2/L3、T4-L3 尚无课程稿。四传统卷宗均是作者侧待答问题。",
         "缺源时不可用模型记忆、未登记网页或模糊引文冒充可靠经证；版本差异未获专家确认。",
         "逐项解决开放来源请求，保留版本/段落/译注定位；由相应语文学与义理专家逐项核对并签实名意见。",
         "馆藏/宗教学术专家、权利人、项目内容团队。"),
        ("GAP-03", "无真实佛学专家审阅、任命或签署", ["REVIEW-T1", "REVIEW-T2", "REVIEW-T3", "REVIEW-T4"], f"南传卷宗 10 问、汉传 12 问、藏传 9 问、跨传统 12 问均为待审材料；观测记录中真实专家签署为 {obs['counts']['real_expert_signatures_recorded_conservative']}。",
         "GPT/DSH 只可做技术复验，不能替代四传统具名专家的内容审阅、身份资质与利益冲突声明。",
         "邀请有相应资质的真实专家，逐条书面答复并签署绑定版本的审阅记录；未决/分歧公开登记；实质改版后重新送审。",
         "用户/项目负责人委任真实专家；本候选不得代为联系、指派或伪造签名。"),
        ("GAP-04", "项目权利清关、授权与再利用范围未落实", ["REG", "RIGHTS-T3", "RIGHTS-T4"], f"登记来源 {obs['rights']['registered_sources']} 个，扩展许可为真的来源 {obs['rights']['expansion_use_allowed_true_count']} 个，开放请求 {obs['rights']['open_registered_requests']} 个，真实授权记录 0。开放声明或公版原件状态不等于本项目取得翻译/汇编/发布许可。",
         "任何新增摘录、翻译、跨传统比较、对外发布或收费都缺权利基础；使用已登记片段也须核对原范围。",
         "逐权利人核对许可原文、适用版本/地区/用途，取得可追溯书面许可或不使用决定；法务就引用、翻译、数据库及平台分发给意见。",
         "各权利人、项目负责人、有资质的法务/权利顾问。"),
        ("GAP-05", "真实模型评测未授权、未运行", ["MODEL-LEDGER", "MODEL-QA"], "36 个计划槽全 not_run；completed=0、真实模型/付费调用=0，prompt_sent/响应/费用均无实值。",
         "没有真实模型输出可评分，更无跨模型比较或效果/安全结论；作者自拟 QA 不是实测成绩。",
         "先取得用户书面授权、预算上限、供应商与数据出境/保密许可；固定提示/版本/参数，实跑后保留不可抵赖原始响应、费用与失败记录，再由独立人工评分。",
         "项目负责人/预算审批人、模型提供方/平台、被授权的评测操作者。"),
        ("GAP-06", "无独立真实人工语义评分与仲裁", ["MODEL-LEDGER", "MODEL-QA"], f"真实人工语义评分 {obs['counts']['real_human_semantic_ratings_declared']}，无候选回应；标注表与仲裁表为空白。",
         "机械计数或作者自评不能证明教义准确性、学习质量或评分信度。",
         "真实模型输出产生后，由合格独立評審依预注册量表盲评，记录分歧、仲裁、信度及与作者关系；不得先看结果改量表。",
         "项目负责人招募具资格且独立的评分员；不把作者/AI 当真人评分。"),
        ("GAP-07", "无真实学习者、同意、反馈或学习成效数据", ["TRIAL", "TRIAL-SIM", "LEARN-FICT"], f"M4-12 十类真实活动计数全 0，真实试用未启动；M4-6 仅 2 份虚构提交/2 份虚构评价，演练是合成流程。",
         "无法声称用户满意、有效、留存、能力提升、适龄或安全；虚构样例不得进入真实效果分母。",
         "伦理及法务批准后，以获批方案招募、取得可验证同意、真实施测并保留撤回/删除凭证；区分完成、反馈、伤害与退出，预注册分析。",
         "项目负责人/研究负责人、伦理审查方、真实参与者；本轮不招募。"),
        ("GAP-08", "伦理、隐私、法务与数据治理未落实", ["TRIAL"], "M4-12 的伦理/人研究审查、隐私与法务审查均 not_reviewed；试用未获授权，真实同意/授权记录 0。",
         "涉及宗教内容、未成年人/脆弱人群、心理风险、个人信息跨境和留存删除时，草案不能代替审查或同意。",
         "取得合格伦理/隐私/法务审查，明确控制者、合法基础、最小化、保留期限、删除/撤回、跨境、供应商处理和申诉；仅用获批最小数据。",
         "伦理委员会/合格审查者、数据保护/法务顾问、项目负责人。"),
        ("GAP-09", "安全转介仅有规则与演练，未经专业验证", ["TRIAL", "TRIAL-SIM"], "M4-12 安全转介仅为草案/合成路径，真实事件/转介/临床审查为 0；课程不能替代医疗或危机服务。",
         "错误转介、延误或把冥想当治疗可能造成伤害；规则文本不等于临床安全或本地资源有效。",
         "由有资质的临床/危机专业人员审阅分诊、升级、排除与转介阈值；核实地区资源、可及性与隐私；获批准后做前测/演练并记录真实事件，不把合成演练计为真实安全证据。",
         "临床心理/精神健康与危机干预专业人员、本地资源机构、伦理审查方。"),
        ("GAP-10", "发布合规、平台收费与用户发布授权未落实", ["PLAN"], "未取得地区/平台发布意见；宗教信息、未成年人保护、广告/收费、自动决策、内容审核、跨境与平台规则的核验均无外部决定。",
         "即使技术包可复现也不能发布、收费或宣传；未获授权收集真实数据。",
         "按目标司法辖区与平台取得书面合规/收费/税务及年龄保护意见；确认用户/项目最终发布决定、域名与数据流，保留所有必要同意与审核。",
         "项目负责人与用户、目标平台、地区合规律师/顾问、支付与财务负责人。"),
        ("GAP-11", "独立复验、正式冻结与用户最终验收未完成", ["PLAN", "OLD-ACCEPT", "OLD-ACCEPT-RECHECK"], "本候选是作者侧交付包；M4-13 及本批均未获 GPT 最终复核，也无用户正式验收。技术自测不是独立认证。",
         "不能以文件齐全、哈希、测试通过或 DSH 复跑代替 GPT 集中复验和用户告知后的最终决定；V0.5 未完成，不能启动 M4-14 或对外。",
         "把本包与解压报告提交 GPT 独立复核，逐条处理发现；由用户在充分知情后另行书面决定验收/冻结及任何后续。若否决，记录原因并重开缺口。",
         "独立复审者 GPT、用户/项目最终决策人；本候选不自行授予。"),
    ]
    rows = []
    for gid, title, refs, observed, impact, closure, owner in gaps:
        rows.append({
            "gap_id": gid, "title": title, "severity": "release_blocking",
            "status": "open", "closed": False, "locally_closed_by_candidate": False,
            "verified_observation": observed, "evidence_refs": refs, "impact": impact,
            "closure_action": closure, "external_owner": owner,
            "closure_evidence_required": "可独立核对、与版本绑定的真实原始凭证/签署/授权/结果；仅本包草案、演练或测试不能关闭此缺口。",
        })
    return {
        "schema_version": "chengfo-v05-closeout-gap-register-v0.1", "generated_date": DATE,
        "status": "open_gaps", "counts": {"total": len(rows), "open": len(rows), "closed": 0, "blocking": len(rows)},
        "scope_note": "以下为仍阻断 V0.5 验收/发布的实质缺口。可离线起草、重算和测试的项目不改变其外部闭环状态；空白表格不计成果。",
        "gaps": rows,
    }


def external_actions():
    rows = [
        ("EXT-01", "南传佛教内容审阅与补源", "南传/巴利文献具名合格专家", ["GAP-01", "GAP-02", "GAP-03"], "EXP-THERAVADA-DRAFT-001",
         ["M4-6 T1-L1 两份课程草稿、M4-7 两卷审阅材料与 10 个问题", "补源咨询：T1-L2、T1-L3 的 2 项开放请求及南传相关未决"],
         ["逐题书面答复、需改处与理由、适用版本/段落", "资质与利益冲突声明、签名及日期的审阅记录", "对补写范围给来源/版本/教义边界意见；不把 AI 草拟当专家意见"]),
        ("EXT-02", "汉传佛教内容审阅与补源", "汉传经论、注疏与 CBETA/大正藏具名合格专家", ["GAP-01", "GAP-02", "GAP-03"], "EXP-HAN-DRAFT-001",
         ["M4-8 T2-L1 草稿与汉传 12 问卷宗、材料绑定", "T2-L2、T2-L3 的开放来源请求与尚未成稿范围"],
         ["逐题回答与修改建议、版本核对", "签名绑定 course_sha256/binding_digest 的真实审阅记录", "补源/注疏引用边界意见"]),
        ("EXT-03", "藏传佛教内容审阅与补源", "藏文语文学、藏传经疏、德格/THDL/84000 版本具名专家", ["GAP-01", "GAP-02", "GAP-03"], "EXP-TIBETAN-DRAFT-001",
         ["M4-9 T3-L1 草稿、版本关系与藏传 9 问", "核心规范 JSON 绑定、来源观察与权利未清事项", "T3-L2、T3-L3 的开放来源请求与未成稿范围"],
         ["逐题答复，核对题名/版本/许可表述与教义边界", "对核心摘要的书面签署意见，或对具体项的有据异议", "补源与版本元数据修正建议；观察到的开放声明不等于清权"]),
        ("EXT-04", "跨传统比较与评价效度审阅", "跨传统比较、佛教教育评价及相应语文学具名专家", ["GAP-01", "GAP-02", "GAP-03", "GAP-06"], "EXP-CROSS-TRADITION-DRAFT-001",
         ["M4-10 T4-L1/L2 草稿、比较矩阵、12 问与六类空缺角色", "T4-L3 开放来源请求与未成稿范围", "M4-11 拟用题库/评分量表的教学与内容效度问题"],
         ["跨传统 12 问逐项回应、过度概括与语境差异意见", "对评价目标/题目/量表的内容效度意见及适用限度", "补充来源与改写方向；不得互相替代各传承所需的专门审阅"]),
        ("EXT-05", "项目权利清关与再利用法律意见", "各权利人、授权部门及有资质的法务/权利顾问", ["GAP-04", "GAP-10"], None,
         ["M4-4 来源清单、7 个登记来源及 8 项开放请求", "M4-8/M4-9/M4-10 权利观察与 M4-10 未获授权记录", "拟用版本/摘录/翻译/汇编/比较、渠道地区、收费与保存计划（待定）"],
         ["逐来源的许可/拒绝/需改写/不使用决定及原始条款证据", "指出仅链接、限既定片段、原样分发或未确认的边界", "就翻译、汇编、数据库、平台分发、收费和跨境的法务意见"]),
        ("EXT-06", "模型评测授权、预算与真实运行许可", "用户/项目负责人、预算审批与模型平台（如适用）", ["GAP-05"], None,
         ["M4-11 36 槽账本、拟测供应商/地区/模型快照、QA 与评分方案", "说明数据将发送给第三方以及费用上限/停止条件"],
         ["用户明确、可追溯的评测及付费调用批准（或拒绝）", "已核实的供应商/地区可用性、预算、数据条款与保密/跨境意见", "获批后才可由操作者实跑；本候选不申请、不付费、不调用"]),
        ("EXT-07", "独立人工语义评分与仲裁", "有相应教义和评测资格、与作者无利益冲突的具名评分员", ["GAP-06"], None,
         ["待真实模型输出产生后提供盲化响应与固定版本评分量表", "说明评分维度、独立性、冲突、仲裁、信度与报告规则", "空白标注表仅作流程模板，非评分结果"],
         ["真实签署的评审/评分记录、分歧与仲裁、信度及过程日志", "对作者未提供真实输出不能凭空评分的情形书面确认", "如作者兼评，明确标非独立并不得称独立人工评分"]),
        ("EXT-08", "真实用户试用伦理、隐私与法务审查", "合格伦理/人研究审查机构、数据保护/隐私与法务顾问", ["GAP-07", "GAP-08"], None,
         ["M4-12 试用草案、数据流、评价计划、六草案表单/记录模板", "年龄/脆弱人群、宗教内容、心理安全、同意撤回删除、跨境与供应商安排", "透明说明当前零真实参与者，不把拟议研究宣传为已开始"],
         ["伦理/隐私/法务书面审查决定及条件", "合法基础、最小化、保留删除、安保/事件响应、申诉机制确认", "仅在其后另获招募/数据收集授权；本轮不招募、不收数据"]),
        ("EXT-09", "安全分诊、危机转介与专业验证", "有资质的临床心理/精神健康、危机干预专家及本地资源机构", ["GAP-09"], None,
         ["M4-12 安全转介草案、合成演练、排除/升级规则", "目标地区真实、可及、语言适配的危机与医疗资源，拟实时测试但不主动联系"],
         ["临床审阅的伤害/禁忌/升级/转介阈值和适龄边界", "对真实资源可及性/费用/隐私/转介闭环的核实方案与记录", "区分教学/支持与治疗；合成演练不计真实事件；本轮不联系资源"]),
        ("EXT-10", "发布合规、平台收费及未成年人保护核验", "目标平台、支付/财务与目标司法辖区的合规顾问", ["GAP-10"], None,
         ["隐私边界与拟发布/收费概念；当前无任何发布或收费授权", "地区、宗教内容、消费者/自动决策、未成年人、内容审核与税务问题清单"],
         ["平台/地区政策与适用法律意见、允许/禁止行为清单", "收费审批、价格与退款/税费流程、安全与投诉机制", "用户对是否、何地、以何形式发布及收费的独立书面决定"]),
        ("EXT-11", "独立复验、正式冻结与最终验收决定", "独立复审者 GPT、知情用户/项目最终决策人", ["GAP-11"], None,
         ["本候选 ZIP、SHA-256、manifest、独立解压复测报告、缺口/阻断意见", "仍保留的 M4-13 与全批开发/测试/证据链"],
         ["独立复核发现、处置与未决事项，不把测试通过写成实质验收", "用户书面验收/不验收/条件批准、正式冻结或重开决定", "如有条件批准须明确可继续/不可继续动作；不得默示授权 M4-14 或对外"]),
    ]
    out = []
    for aid, title, role, gaps, rev, materials, asks in rows:
        out.append({
            "action_id": aid, "title": title, "external_owner_role": role, "gap_ids": gaps,
            "expert_review_id": rev, "materials_to_attach_when_authorized": materials,
            "requested_respondables": asks, "status": "draft_not_sent", "sent": False,
            "contacted": False, "contact_details": None, "external_activity_recorded": 0,
            "prerequisite": "仅在用户明确同意并完成相应授权后，由用户/获授权人决定是否发送；本包仅起草。",
            "closure_evidence": "真实且可独立核验的回复、签署、授权、批件或决定；自动回复、合成演练、模板和本批自测不算。",
        })
    return {
        "schema_version": "chengfo-v05-closeout-external-actions-v0.1", "generated_date": DATE,
        "status": "drafted_not_contacted", "counts": {"total": len(out), "sent": 0, "contacted": 0, "externally_completed": 0},
        "notice": "这些是对外待办和内部准备说明，不是已经发出的邀请或承诺。没有收件人姓名、地址、发送时间或外部回复。",
        "actions": out,
    }


def email_templates(actions):
    intros = {
        "EXT-01": "拟邀请有南传佛教与巴利文献审阅资历的具名专家，审阅 T1-L1 两份作者草稿并协助明确缺源/版本边界。",
        "EXT-02": "拟邀请有汉传经论、注疏与 CBETA/大正藏版本经验的具名专家，审阅 T2-L1 作者草稿与 12 个待答问题。",
        "EXT-03": "拟邀请藏文语文学及藏传经疏/版本专家，核对 T3-L1 作者草稿、题名与版本关系，并回答 9 个待答问题。",
        "EXT-04": "拟邀请跨传统比较、佛教教育与评价效度专家，审阅 T4-L1/L2 草稿，检查过渡概括、语境差异及拟用评分材料。",
        "EXT-05": "拟向权利人/合格法务顾问核实相关版本与拟议用途的权利边界。本信不预设许可已取得，也不把开放声明等同项目授权。",
        "EXT-06": "拟请项目负责人/预算审批人决定是否授权真实模型评测及费用。当前 36 槽均未运行；未获明确批准前不应发送提示或产生费用。",
        "EXT-07": "拟邀请合格、独立的真实评分员，待真实候选输出产生后按固定版本量表盲评；当前无真实响应，不能先填分。",
        "EXT-08": "拟请伦理/隐私/法务审查者评估拟议的小规模用户试用。当前未招募、未收集真实数据，本信是准备材料而非招募广告。",
        "EXT-09": "拟请合格临床/危机干预专业人员及本地资源方审阅安全分诊与转介方案；课程不代替医疗/危机服务，当前无真实事件。",
        "EXT-10": "拟请平台/合规/支付专业人员就未来可能的发布与收费给书面边界意见。当前没有发布、收费或用户数据收集授权。",
        "EXT-11": "拟提交独立复验与最终决定。技术自测、哈希或自动测试通过不等同于实质验收、正式冻结或发布批准。",
    }
    out = []
    for a in actions["actions"]:
        aid = a["action_id"]
        materials = "\n".join(f"  - {m}" for m in a["materials_to_attach_when_authorized"])
        asks = "\n".join(f"  - {m}" for m in a["requested_respondables"])
        body = "\n".join([
            "[收件人称谓]：", "",
            intros[aid], "",
            f"事项：{a['title']}（内部跟踪号 {aid}）",
            "拟请审阅/确认的材料（仅在获授权后附实际版本）：",
            materials, "",
            "希望得到的书面回应：",
            asks, "",
            "边界与请求：",
            "  - 请以实际可核的版本、段落、依据与适用的个人/机构资质回应；如有利益冲突、无法回答或认为应停止，请明确说明。",
            "  - 空白模板、AI/作者自拟意见、虚构样例或合成演练不能代签；您的真实意见须绑定材料版本，实质修改后可能需要重新审阅。",
            "  - 请勿在普通邮件中发送真实学习者身份、隐私数据或未经批准的敏感资料。",
            "  - [费用/无偿、范围、期限、交付格式、保密与数据处理：由用户确认后再填写；本模板不作任何付款承诺。]", "",
            "请回复是否愿意/适合参与及可处理的范围；拒绝或未回复均不会被记录为同意。",
            "[项目负责人/获授权发件人占位]",
            "[授权依据/日期占位]", "",
        ])
        out.append({
            "template_id": "MAIL-" + aid.split("-")[1], "action_id": aid,
            "status": "draft_not_sent", "addressee_placeholder": a["external_owner_role"],
            "recipient_specifics": "由用户填写真实、合法的具名收件人/渠道；不得用模板自行猜测或获取邮箱。",
            "subject": f"[待用户授权后发送] {a['title']} — 材料版本与书面意见请求（{aid}）",
            "body": body,
            "required_before_send": [
                "用户明确选择该动作并批准发送范围/预算（如涉及费用）",
                "填妥真实收件人与授权发件人；删除无依据的承诺",
                "附上或指向经哈希绑定的正确版本与最小必要材料；不夹带未授权真实数据",
                "如涉人类研究、专家报酬、数据出境、临床或收费，先完成相应对价/合规审批",
            ],
            "sent": False, "sent_at": None,
        })
    return {
        "schema_version": "chengfo-v05-closeout-email-templates-v0.1", "generated_date": DATE,
        "status": "copyable_drafts_not_sent", "counts": {"templates": len(out), "sent": 0},
        "placeholders": ["[收件人称谓]", "[项目负责人/获授权发件人占位]", "[授权依据/日期占位]", "[费用/无偿、范围、期限、交付格式、保密与数据处理]"],
        "notice": "以下邮件均为未发送的内部草稿。复制不代表发送、招揽、授权、委托、付款或形成合同；不能自动外发。",
        "templates": out,
    }


def form_checklist(workspace):
    ws = Path(workspace).resolve()
    # (id, gate, package, relative path, status, use boundary)
    specs = [
        ("FORM-EXP-01", "expert_content_review", "chengfo-v05-m4-7", "templates/expert-review-record.template.json", "author_template_blank", "南传作者侧审阅记录模板；无真实意见或签名。"),
        ("FORM-EXP-02", "expert_content_review", "chengfo-v05-m4-7", "templates/signature-record.template.json", "author_template_blank", "签名页模板本身不是签章或授权。"),
        ("FORM-EXP-03", "expert_content_review", "chengfo-v05-m4-8", "templates/expert-review-record.template.json", "author_template_blank", "汉传审阅记录模板；无已分配或已签专家。"),
        ("FORM-EXP-04", "expert_content_review", "chengfo-v05-m4-9", "templates/expert-review-form.md", "author_template_blank", "藏传待审表；not_a_signature 意图保持。"),
        ("FORM-EXP-05", "expert_content_review", "chengfo-v05-m4-10", "templates/expert-response.template.md", "author_template_blank", "跨传统待答模板；真实审阅者、答复、签署均无。"),
        ("FORM-RIGHTS-01", "rights_authorization", "chengfo-v05-m4-8", "templates/grant-record.template.json", "author_template_blank", "授权记录模板，非已授予的权利。"),
        ("FORM-RIGHTS-02", "rights_authorization", "chengfo-v05-m4-9", "templates/source-gap-register.md", "author_template_blank", "待补来源/权利问题登记模板，不是清权意见。"),
        ("FORM-MODEL-01", "model_evaluation", "chengfo-v05-m4-11", "records/model-call-record.template.json", "author_template_blank", "计划调用记录模板；没有实际调用内容或费用。"),
        ("FORM-MODEL-02", "human_semantic_annotation", "chengfo-v05-m4-11", "annotation/annotator-A.blank.csv", "blank_entry_table", "独立评分员 A 空白表，无真实语义评分。"),
        ("FORM-MODEL-03", "human_semantic_annotation", "chengfo-v05-m4-11", "annotation/annotator-B.blank.csv", "blank_entry_table", "独立评分员 B 空白表，无真实语义评分。"),
        ("FORM-MODEL-04", "human_semantic_annotation", "chengfo-v05-m4-11", "annotation/adjudication.blank.csv", "blank_entry_table", "仲裁空白表，无真实分歧或裁决。"),
        ("FORM-TRIAL-01", "ethics_and_consent", "chengfo-v05-m4-12", "forms/participant-information-and-consent.draft.md", "draft_form_not_for_signature", "说明与同意草案；未获伦理/法务批准，非真实可签同意书。"),
        ("FORM-TRIAL-02", "real_user_trial", "chengfo-v05-m4-12", "forms/anonymous-feedback.draft.md", "draft_form_no_real_entries", "匿名反馈草案；真实反馈 0。"),
        ("FORM-TRIAL-03", "real_user_trial", "chengfo-v05-m4-12", "forms/learning-check-participant.draft.md", "draft_form_no_real_entries", "学习检查草案；真实学习记录 0。"),
        ("FORM-TRIAL-04", "ethics_and_consent", "chengfo-v05-m4-12", "forms/withdrawal-deletion-request-and-receipt.draft.md", "draft_form_no_real_entries", "撤回/删除与回执草案；无真实申请或回执。"),
        ("FORM-TRIAL-05", "safety_and_operations", "chengfo-v05-m4-12", "forms/safety-referral-card.draft.md", "draft_form_unvalidated", "安全转介草案；未经临床/本地资源验证，无真实事件。"),
        ("FORM-TRIAL-06", "real_user_trial", "chengfo-v05-m4-12", "forms/facilitator-runbook.draft.md", "draft_runbook_unapproved", "主持人手册草案；无已实施真实场次。"),
        ("FORM-TRIAL-07", "ethics_and_consent", "chengfo-v05-m4-12", "templates/consent-record.template.json", "record_template_blank", "真实同意记录模板；真实同意记录 0。"),
        ("FORM-TRIAL-08", "real_user_trial", "chengfo-v05-m4-12", "templates/feedback-record.template.json", "record_template_blank", "真实反馈模板；真实反馈记录 0。"),
        ("FORM-TRIAL-09", "safety_and_operations", "chengfo-v05-m4-12", "templates/incident-record.template.json", "record_template_blank", "事件记录模板；真实安全事件 0，亦不得把缺记录当作无风险证明。"),
        ("FORM-TRIAL-10", "real_user_trial", "chengfo-v05-m4-12", "templates/paired-learning-record.template.json", "record_template_blank", "配对学习记录模板；真实学习记录 0。"),
        ("FORM-TRIAL-11", "ethics_and_consent", "chengfo-v05-m4-12", "templates/withdrawal-record.template.json", "record_template_blank", "撤回记录模板；真实撤回/删除记录 0。"),
        ("FORM-TRIAL-12", "human_semantic_annotation", "chengfo-v05-m4-12", "review/constructed-scoring-sheet.template.csv", "constructed_template_blank", "作者构造评分表，不绑真实输出/真人评分。"),
        ("FORM-TRIAL-13", "human_semantic_annotation", "chengfo-v05-m4-12", "review/manual-review-register.template.json", "review_register_blank", "人工审阅登记模板；真实审阅记录 0。"),
    ]
    rows = []
    for fid, gate, pkg, rel, status, boundary in specs:
        p = ws / pkg / rel
        if not p.is_file():
            raise FileNotFoundError(f"form/template missing: {pkg}/{rel}")
        rows.append({
            "form_id": fid, "gate": gate, "path": f"{pkg}/{rel}",
            "form_type": p.suffix.lstrip("."), "status": status, "sha256": sha256_file(p),
            "bytes": p.stat().st_size, "real_completed_entries": 0,
            "usable_as_real_human_or_authorization_evidence": False, "boundary": boundary,
        })
    return {
        "schema_version": "chengfo-v05-closeout-form-checklist-v0.1", "generated_date": DATE,
        "status": "all_templates_blank_or_draft_no_completed_real_form",
        "counts": {"listed": len(rows), "blank_or_draft": len(rows), "real_completed_entries_total": 0, "usable_as_real_evidence": 0},
        "notice": "清单定位真实存在的上游空白/草案文件，不代表可在未经审查时直接用于真人、收费或临床场景。字段、法律措辞、数据处理和可及性须经相应外部审查后定版。",
        "forms": rows,
        "not_yet_completed_from_supplied_evidence": [
            {"document": "有真实具名审阅者、逐题回应、资质/利益冲突与版本绑定的专家记录", "gate": "expert_content_review"},
            {"document": "已签权利许可/拒绝或不使用决定及适用版本范围", "gate": "rights_authorization"},
            {"document": "用户对模型选择、提示外发、数据条款及预算的明确书面授权", "gate": "model_evaluation"},
            {"document": "真实候选输出、独立人工语义评分与仲裁的已填记录", "gate": "human_semantic_annotation"},
            {"document": "伦理/隐私/法务审查决定、获批最终同意与数据流程", "gate": "ethics_and_consent"},
            {"document": "真实参与者同意、反馈、学习、撤回/删除及真实安全事件记录", "gate": "real_user_trial"},
            {"document": "临床审阅及经核实的本地转介资源/升级链", "gate": "safety_and_operations"},
            {"document": "发布合规/平台收费/未成年人保护外部意见", "gate": "publication"},
            {"document": "用户最终验收/正式冻结决定及独立复验结论", "gate": "acceptance_and_governance"},
        ],
    }


def _question_rows(raw, id_keys, text_key="question"):
    out = []
    for q in raw:
        qid = next((q.get(k) for k in id_keys if q.get(k) is not None), None)
        if not qid:
            raise ValueError("question without identifier")
        out.append({
            "question_id": qid, "topic_or_role": q.get("topic") or q.get("domain") or q.get("role_id"),
            "question": q[text_key], "audience_if_authored": q.get("audience"),
            "linked_refs": q.get("linked_objective_ids") or q.get("linked_evidence_ids") or q.get("related_evidence_ids") or q.get("links") or [],
            "status_in_upstream": q.get("state") or q.get("status"),
            "real_response_recorded_here": False,
        })
    return out


def expert_review_dossiers(workspace):
    ws = Path(workspace).resolve()
    d7 = read_json(ws / "chengfo-v05-m4-7/data/review-dossiers.json")
    d8 = read_json(ws / "chengfo-v05-m4-8/data/expert-review-dossier.json")
    d9 = read_json(ws / "chengfo-v05-m4-9/data/expert-review-dossier.json")
    d10 = read_json(ws / "chengfo-v05-m4-10/data/expert-review-dossier.json")
    south_q = []
    for dossier in d7["dossiers"]:
        south_q += _question_rows(dossier.get("question_bindings", []), ["question_id"])
    han = d8["dossiers"][0]
    han_materials = []
    for b in han.get("material_bindings", []):
        rel = b.get("file")
        p = ws / "chengfo-v05-m4-8" / rel if rel else None
        han_materials.append({"recorded_path": rel, "recorded_sha256": b.get("sha256"),
                              "recorded_size": b.get("size"), "exists_in_workspace": bool(p and p.is_file()),
                              "current_byte_sha256": sha256_file(p) if p and p.is_file() else None})
    tib = d9
    tib_binding = []
    for rel in tib["binding"]["core_paths"]:
        p = ws / "chengfo-v05-m4-9" / rel
        rec = tib["binding"]["core_file_canonical_sha256"].get(rel)
        tib_binding.append({"path": rel, "recorded_canonical_sha256": rec,
                            "current_byte_sha256": sha256_file(p),
                            "current_canonical_sha256": sha256_file_bytes_canonical(p)})
    cross_files = []
    for rel in ["data/expert-review-dossier.json", "data/course-T4-L1.json", "data/course-T4-L2.json", "data/comparison-matrix.json"]:
        p = ws / "chengfo-v05-m4-10" / rel
        cross_files.append({"path": rel, "current_byte_sha256": sha256_file(p), "bytes": p.stat().st_size})
    reviews = [
        {
            "review_id": "EXP-THERAVADA-DRAFT-001", "tradition": "南传", "focus": "修学次第、巴利/汉译术语与经证",
            "required_expertise": "南传佛教义理与巴利文献；能核对相应部/中部等源文、译本与注释边界。",
            "status": "draft_for_external_review_not_sent", "assigned_experts": 0, "real_signatures": 0,
            "existing_draft_modules": ["T1-L1"], "not_yet_written_modules": ["T1-L2", "T1-L3"],
            "source_dossier": {"path": "chengfo-v05-m4-7/data/review-dossiers.json", "sha256": sha256_file(ws / "chengfo-v05-m4-7/data/review-dossiers.json")},
            "current_material_hashes": [
                {"path": "chengfo-v05-m4-6/data/course.json", "sha256": sha256_file(ws / "chengfo-v05-m4-6/data/course.json")},
                {"path": "chengfo-v05-m4-7/data/review-dossiers.json", "sha256": sha256_file(ws / "chengfo-v05-m4-7/data/review-dossiers.json")},
            ],
            "recorded_version_bindings": [{"dossier_id": x.get("dossier_id"), "lesson_id": x.get("lesson_id"), "course_version": x.get("course_version"), "recorded_lesson_draft_sha256": x.get("lesson_draft_sha256"), "recorded_dossier_sha256": x.get("dossier_sha256")} for x in d7["dossiers"]],
            "author_side_counts": d7["counts"],
            "questions": south_q,
            "limits": ["两卷共 10 问是作者待答问题，非专家回答；82 个审阅项、18 个待验证项也不等于外部结论。", "T1-L1 草稿审阅不能替代 T1-L2/L3 的补源、成稿与单独审阅；不得以一传统名义覆盖全路径。"],
        },
        {
            "review_id": "EXP-HAN-DRAFT-001", "tradition": "汉传", "focus": "汉传经论、注疏、CBETA/大正藏版本与教学表述",
            "required_expertise": "; ".join(han.get("required_expertise", [])),
            "status": "draft_for_external_review_not_sent", "assigned_experts": int(d8["counts"].get("assigned_experts", 0)), "real_signatures": int(d8["counts"].get("signatures", 0)),
            "existing_draft_modules": ["T2-L1"], "not_yet_written_modules": ["T2-L2", "T2-L3"],
            "source_dossier": {"path": "chengfo-v05-m4-8/data/expert-review-dossier.json", "sha256": sha256_file(ws / "chengfo-v05-m4-8/data/expert-review-dossier.json")},
            "recorded_dossier_id": han.get("dossier_id"), "recorded_course_version": han.get("course_version"),
            "recorded_course_sha256": han.get("course_sha256"), "recorded_binding_digest": han.get("binding_digest"),
            "current_course_byte_sha256": sha256_file(ws / "chengfo-v05-m4-8/data/course.json"),
            "recorded_material_bindings": han_materials,
            "author_side_counts": d8["counts"],
            "questions": _question_rows(han.get("review_questions", []), ["question_id"]),
            "limits": [han.get("limits", ["卷宗与绑定的限制以上游原文为准"])[0], "待分配、待审、待签；不能把 JSON/Markdown 模板计为汉传专家审阅。", "现有 T2-L1 单课审阅不覆盖未成稿的 T2-L2/L3。"],
        },
        {
            "review_id": "EXP-TIBETAN-DRAFT-001", "tradition": "藏传", "focus": "藏文语文学、题名/版本/来源观察及藏传义理边界",
            "required_expertise": "藏文阅读、藏传经论与注疏、德格/THDL/84000 题名和版本关系；对开放许可表述仅作文献观察核验，不代替法律意见。",
            "status": tib.get("status"), "assigned_experts": 0, "real_signatures": tib.get("real_expert_signatures"),
            "existing_draft_modules": ["T3-L1"], "not_yet_written_modules": ["T3-L2", "T3-L3"],
            "source_dossier": {"path": "chengfo-v05-m4-9/data/expert-review-dossier.json", "sha256": sha256_file(ws / "chengfo-v05-m4-9/data/expert-review-dossier.json")},
            "recorded_binding_method": tib["binding"]["method"],
            "recorded_bundle_core_sha256": tib["binding"]["bundle_core_sha256"],
            "core_binding_checks": tib_binding,
            "binding_invalidation_rule": tib["binding"].get("invalidation_rule"),
            "questions": _question_rows(tib.get("questions", []), ["id"]),
            "limits": ["not_a_signature=true，真实专家签名、任命为 0；专家审阅与 GPT/DSH 技术复验是不同流程。", "版本/开放声明的作者观察不是清权，且任何核心文件改动可能使既有意见失效。", "T3-L1 单课待审不能覆盖 T3-L2/L3 或整个藏传路径。"],
        },
        {
            "review_id": "EXP-CROSS-TRADITION-DRAFT-001", "tradition": "跨传统", "focus": "比较方法、过度概括、术语不可通约性与佛教教育评价效度",
            "required_expertise": [(x.get("role_id"), x.get("required_expertise")) for x in d10.get("vacant_roles", [])],
            "status": "draft_for_external_review_not_sent", "assigned_experts": int(d10.get("real_appointments", 0) or 0), "real_signatures": int(d10.get("real_expert_signatures", 0) or 0),
            "existing_draft_modules": ["T4-L1", "T4-L2"], "not_yet_written_modules": ["T4-L3"],
            "source_dossier": {"path": "chengfo-v05-m4-10/data/expert-review-dossier.json", "sha256": sha256_file(ws / "chengfo-v05-m4-10/data/expert-review-dossier.json")},
            "recorded_core_binding_sha256": d10.get("bound_core_sha256"),
            "recorded_version_bindings_digest": d10.get("version_bindings_sha256") or d10.get("binding_sha256"),
            "current_material_hashes": cross_files,
            "review_roles": d10.get("vacant_roles", []),
            "questions": _question_rows(d10.get("questions", []), ["question_id"]),
            "limits": [d10.get("notice") or "卷宗为作者待审材料，不是真实专家意见。", "六类角色均不得由作者或通用模型自动签署；同一专家可同时具备多项资格，但不得虚增为真实任命。", "T4-L3 尚无草稿，跨传统 L1/L2 的准备不认证全路径；缺失的原典/注疏不能以泛化比较替代。"],
        },
    ]
    return {
        "schema_version": "chengfo-v05-closeout-expert-review-dossiers-v0.1", "generated_date": DATE,
        "status": "four_author_side_review_handoffs_not_sent", "counts": {"dossiers": len(reviews), "questions": sum(len(r["questions"]) for r in reviews), "assigned_real_experts": 0, "recorded_real_signatures": 0, "externally_sent": 0},
        "notice": "四份均为待外送副本/索引，零任命、零真实回应、零签署。题面和上游版本哈希来源已标明；不能把问题数或空白签名栏解释为实质审阅完成。",
        "dossiers": reviews,
    }


def sha256_file_bytes_canonical(path):
    """Canonical JSON digest used by M4-9 for its recorded version binding."""
    obj = read_json(path)
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    from hashlib import sha256
    return sha256(raw).hexdigest()


def build_all_handoffs(workspace):
    gaps = gap_register(workspace)
    actions = external_actions()
    return {
        "gap-register.json": gaps,
        "external-actions.json": actions,
        "outbound-email-templates.json": email_templates(actions),
        "form-checklist.json": form_checklist(workspace),
        "expert-review-dossiers.json": expert_review_dossiers(workspace),
    }
