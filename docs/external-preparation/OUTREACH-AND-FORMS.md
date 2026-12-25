# 可复制的未发送消息与表单清单

> 所有模板均为 `draft_not_sent`；未提交、未预约、未支付、未承诺任何回报。发送前由用户指定合法发件身份，核验当前官方渠道，替换方括号，删去无关请求，并先取得用户对外联系授权。不得使用未授权的高校/机构/专家署名。

## 表单与渠道清单

| ID | 对象 | 渠道/入口 | 状态 |
|---|---|---|---|
| FORM-84000-CONTACT | 84000 | https://84000.co/ 或 https://github.com/84000/ 的当前官方联系／数据合作入口（本次官网超时，具体URL待发送前核验） | not_submitted |
| FORM-KVP-CONTACT | Khyentse Vision Project | https://www.khyentsevision.org/contact/ | not_submitted |
| FORM-CBETA-EMAIL | CBETA／CBETA基金会 | service@cbeta.org（来自官方版权公告的公开搜索索引；发送前重新核对官网） | not_sent |
| FORM-EXPERT-ROSTER | 11位可邀公开候选专家（见experts.json；另有1位screened_out，不可邀请） | 按用户选择与现行官方页逐人确认；仅联系当前官方机构入口或经发送前核验的公开联系途径，不预置任何个人邮箱/电话。已筛出的Bhikkhu Anālayo不在本表邀请范围；Paul L. Swanson仅由NIRC页面当前官方入口核验联系；其余逐人复核。 | not_contacted |
| FORM-ETHICS-PRIVACY | 待用户确定司法辖区和机构的REB/IRB/隐私负责人 | 由用户指定机构官方入口；未选择、未申请、未获豁免 | not_started |
| FORM-LEGAL-CONTRACT-PAYMENT | 待用户聘用律师/会计及合同相对方 | 由用户选择正式执业渠道；未咨询、未签约、未付款 | not_started |
| FORM-PLATFORM-SAFETY | 未来平台/云/支付供应商、临床安全和无障碍负责人 | 尚未选平台或服务商，未申请接入、未提交支付或安全审查 | not_started |

### FORM-84000-CONTACT — 84000

- 类型：`not_confirmed_due_to_timeout`；发送/提交状态：`not_submitted`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 发件人合法身份与机构/独立性
  - 固定Toh210版本/hash
  - 逐项许可场景和拟使用方式
  - 内部阅读/公开免费/收费/AI与API区分
  - 确认回复的权限人与书面形式
- 当前阻断：
  - 用户未授权对外联系
  - 官网及官方条款未本次直连成功，须重新核验

### FORM-KVP-CONTACT — Khyentse Vision Project

- 类型：`public_web_contact_form`；发送/提交状态：`not_submitted`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 姓名/有效联系邮箱/身份
  - B444固定版本、页码、hash与CC BY-NC-ND4.0原文
  - 列明内部复制、公开免费教学、翻译/改写/音频、模型输入、收费与底本权利问题
  - 请转交有许可权限者并保全回执
- 当前阻断：
  - 用户未授权对外联系
  - 表单字段以实际打开时为准，本包未代提交

### FORM-CBETA-EMAIL — CBETA／CBETA基金会

- 类型：`email_publicly_listed_pending_recheck`；发送/提交状态：`not_sent`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 合法发件身份
  - 固定T30n1564/T42n1824与既有X0549/T1712的精确ID、URL、commit/hash
  - 电子校勘/底本/标点/衍生许可逐项问题
  - 免费、平台费、捐赠、广告、收费与营利条件
  - 授权人/书证/许可条件
- 当前阻断：
  - 用户未授权对外联系
  - 需重新确认收件地址和有权答复者

### FORM-EXPERT-ROSTER — 11位可邀公开候选专家（见experts.json；另有1位screened_out，不可邀请）

- 类型：`multi_channel_pool_not_contacted`；发送/提交状态：`not_contacted`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 身份与发件主体
  - 每人拟审模块/题号/交付，每模块各8题及版本哈希
  - 付款主体、酬金与时间
  - COI、合同、保密、具名/匿名与引用许可
  - 发送前复核公开官方机构入口；未答复不复催群发、不冒充机构推荐
- 当前阻断：
  - 用户未选定/授权人员
  - 未设预算与合同流程
  - 公开职位需发送前复核；未收录个人邮箱或电话，不把公开可得性直接当作受邀意愿

### FORM-ETHICS-PRIVACY — 待用户确定司法辖区和机构的REB/IRB/隐私负责人

- 类型：`not_started`；发送/提交状态：`not_started`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 研究目的、人群、样本量、排除标准
  - 学习/宗教/情绪/心理健康数据类别、风险与保护
  - 成人知情同意/退出/删除/补偿/转介
  - 数据处理/人工评分/AI与云供应商/跨境
  - 伦理提交表和审批所需时长费用
- 当前阻断：
  - 无法域/机构
  - 无研究方案与预算
  - 用户未授权

### FORM-LEGAL-CONTRACT-PAYMENT — 待用户聘用律师/会计及合同相对方

- 类型：`not_started`；发送/提交状态：`not_started`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 运营主体/法域/税务
  - 版权底本链、许可/ND/NC/收费
  - 专家及译者合同、发票、税款和外汇
  - 隐私声明、消费者/退款/订阅/广告、保险与责任限制
- 当前阻断：
  - 无预算/合同授权
  - 无运营主体与收费方案

### FORM-PLATFORM-SAFETY — 未来平台/云/支付供应商、临床安全和无障碍负责人

- 类型：`not_started`；发送/提交状态：`not_started`。
- 实际观察到的字段：无（本包未实际打开/递交该入口，须发送前核实，不虚构表单字段）
- 需准备：
  - 数据存储/访问/日志/MFA/加密/删除和供应商AI训练条款
  - 支付PCI/退款/订阅/税务与广告合规
  - 冥想/创伤/自伤风险红线、转介和事故响应
  - 无障碍测试和客服流程
  - 渗透测试/安全认证/DPA或等效证明
- 当前阻断：
  - 未有公开或收费服务计划
  - 无供应商选择和安全/预算批准

## 消息草稿

### MSG-84000-RIGHTS-EN｜84000数据合作／许可负责人

- 语言：`en`；状态：`draft_not_sent`。
- 发送途径：先经84000官网当前公开联系入口核验；本包没有已确认可用的收件邮箱，不猜地址
- 拟主题：[Draft] Permission scope inquiry for Toh 210 translation, introduction and notes in a limited Buddhist study project

```text
Dear 84000 team,

My name is [verified sender name], representing [legal entity or clearly identified individual project]. We are preparing a non-public, non-commercial internal review of a limited Buddhist study module and would like to clarify rights before deciding whether any public pilot is possible.

We consulted the pin of raw.githubusercontent.com/84000/data-tei/master/toh210.xml on 2026-12-25 (129,151 bytes; SHA-256 ae6af711abb0c9775ff92166e8af0feaca8e4be69fb0dafe12b659b7f569c2ba). Its imprint states CC BY-NC-ND 3.0, while search-indexed Terms of Use material appears to distinguish translation metadata from translation data/API cooperation. The official terms page did not load for us, so we are not relying on that summary as a licence.

Could you confirm in writing, for the exact archived version and current version:
1. Which licences or written agreements cover the Tibetan text, English translation, introduction, footnotes, glossary and TEI/API data separately?
2. May a small internal panel store the file and quote limited passages for confidential scholarly review?
3. Would a free public course, a fee-based course, or a platform that charges fees each require separate permission?
4. Are machine retrieval, model input, adaptation, translation or derivative teaching notes permitted; if so, under what terms?
5. Is a data/API agreement available, and who has authority to confirm the final scope?

We will not publish, redistribute the full file, use it commercially, or input it into a third-party AI service without your written direction. [Optional: We can send a one-page scope description and exact passages requested.]

Thank you,
[verified sender name]
[legal entity, address, email, telephone]
[date if sent]
```

### MSG-KVP-RIGHTS-EN｜Khyentse Vision Project编辑／许可负责人；必要时请转原藏文底本权利方

- 语言：`en`；状态：`draft_not_sent`。
- 发送途径：官方公开联系表 https://www.khyentsevision.org/contact/ ；尚未提交
- 拟主题：[Draft] Clarification of CC BY-NC-ND 4.0 scope for B444, The Light of Definitive Meaning

```text
Dear Khyentse Vision Project team,

My name is [verified sender name], representing [legal entity or clearly identified individual project]. We are checking whether we may use the publicly released PDF B444, The Light of Definitive Meaning: A Lamp That Illuminates the Profound Perfection of Wisdom (36 pages; downloaded 2026-12-25; SHA-256 13ee809d936603fcb0756a92ed9e91244005226dd2a20958f655b826f390b0de). Page 2 states CC BY-NC-ND 4.0. We have not redistributed the file and have not built a course around it.

We understand that public availability is not a final clearance for teaching. Could you confirm in writing:
1. Which parts are original Tibetan, English translation, introduction, notes and design, and who holds or can license each part, including the underlying Kabum edition?
2. Does ND prevent creating teaching summaries, modern-Chinese translations, subtitles, audio, or other adapted course material even when offered without charge?
3. Is a free public course permitted; does a fee, donation request, advertising or platform fee make the use commercial?
4. May the PDF or short extracts be stored in a restricted review system, quoted in an internal memo, or supplied as model input?
5. Is commercial use possible through a separate licence, and who should we contact for terms and the correct attribution?

If some uses are not permitted, we will respect that and retain only bibliographic metadata or remove the material. [Optional: Our proposed internal/external use is described in the attached one-page scope note.]

Thank you,
[verified sender name]
[legal entity, address, email, telephone]
[date if sent]
```

### MSG-CBETA-RIGHTS-ZH｜CBETA基金会／版权负责人；必要时转底本版权者

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：官方版权公告公开搜索索引显示 service@cbeta.org；发送前重新核验并抄送/改用官方现行渠道
- 拟主题：【草稿·未发送】咨询CBETA文本在内部编审、免费课程及未来收费场景下的授权范围

```text
CBETA团队／版权负责人：

您好。我是[经核验的发送人姓名]，代表[机构全称或明确说明的个人项目]。我们正在筹备一个限定的佛教学习材料内部编审，希望先确认所用版本的许可，再决定是否可能开展免费公开试点。我们未公开分发或商业利用所查询文本。

本次核对来自 cbeta-org/xml-p5 固定提交 7a838f655fbcc8232caccf9c155857e658452779 的 T30n1564.xml（709,395字节；SHA-256 c47722ff995becfd338e1b509b604ae1d3efa1bbce4ee75ec513b7eb9c8374de）、T42n1824.xml（1,321,820字节；SHA-256 12274e22c34751762928637118cb135b3a8ea6f8a82c7a01028b5b978e657f45），并参考既有归档的 X26n0549、T33n1712。归档XML标头可见非商业分发并保留标头的提示；贵会公开版权说明似区分非营利与营利。

请书面确认以下各项，或告诉我们应查阅/签署的正式协议：
1. 电子校勘、新式标点、CBETA转化工作与底本本身，各自的权利人与许可分别是什么？
2. 内部受限专家审阅能否复制/引用固定XML；公开免费在线课程、下载讲义、翻译改编和收费课程分别是否允许？
3. 非营利免费课程若由平台收取费用、接受捐赠、放广告或以后收费，是否仍属非营利？
4. 保留版权标头、署名、同一许可或其他条件的具体要求是什么；是否允许衍生教学内容？
5. 营利时除CBETA协会外，还需要哪些底本版权者同意；可否取得适用于商业场景的许可？
6. 将文本输入第三方检索/AI或提供API给外部服务是否另需许可？

我们理解网页版权说明不等于针对具体用途的许可书，也不会在收到正式答复前声称已清权。

此致
[经核验的发送人姓名]
[机构/个人、地址、邮箱、电话]
[若实际发送，填日期]
```

### MSG-EXPERT-T1-PALI-ZH｜南传／巴利文语文学与注疏研究专家

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：由用户选择并核验专家当前官方联系方式；本包未发送
- 拟主题：【拟邀函·未发送】南传巴利佛教学习材料限定范围独立审阅

```text
[专家姓名]教授／长老您好：

我是[经核验的邀请人姓名]，代表[机构或明确说明的个人项目]。我们正在做南传巴利佛教入门至中级学习材料的作者侧准备，[不使用任何机构名义为该材料背书]。在公开发布前，我们希望对四圣谛、缘起、八正道、五蕴、业与无我以及经／注／现代解释的分层做限定范围的独立审阅。

想请教您是否愿意承接，或是否方便推荐更合适的审稿人：
- 审阅范围：[选择T1-L1、T1-L2、T1-L3中的一个或多个；每个所选模块各附8题，写明模块ID、题号与原题版本哈希；不把多模块说成总8题]。
- 交付：对现有草稿或候选大纲逐题书面意见，标明版本/页码/引文，区分可保留、须更正、无法判断；说明阿含／尼柯耶、经注论藏与现代学术转译层次。
- 时间：[起止日期]；形式：[书面为主/一次线上讨论可提议]。
- 报酬：[拟酬金或请提供您的费率]；[是否有可承担付款的机构/合同流程]；[税费由何方承担]。
- 独立性与利益冲突：请披露宗派、机构、商业关系及是否方便具名。
- 同意边界：我们会另请确认是否可在不误称背书的前提下致谢；未同意不公开姓名，不接受匿名冒签。

我们不会要求您确认自己未审的模块，也不会把回复用于宗教医疗、修行效果保证或商业宣传。如您不感兴趣，无须说明理由。

谢谢您考虑。
[经核验的发件身份、联系方式、日期]
```

- **可按同意专长选择的模块（每模块各8题）：** T1-L1, T1-L2, T1-L3
- **版本与附卷说明：** 仅附收件人同意且在其专长内的模块；每个所选模块各8题，列明模块ID、逐题编号、原题版本哈希；不可把多模块合并成笼统的“附件8题”，T4-L3仅为候选范围而非新增问题集。

### MSG-EXPERT-T2-HAN-ZH｜汉传天台／华严及汉文佛教文献学专家

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：由用户选择并核验专家当前官方联系方式；本包未发送
- 拟主题：【拟邀函·未发送】汉传天台／华严注疏与有限比较课程的独立审阅

```text
[专家姓名]教授您好：

我是[经核验的邀请人姓名]，代表[机构或明确说明的个人项目]，正在准备[内部限定探究性审阅／不收费的试教范围与权利及伦理审核后试点]。想请教您是否愿意或有时间担任独立审阅人，并先确认专长范围。

目前重点不在泛论『空』，而是核对以下文本层次：明代因缘生起组传法的《般若心经正眼》X0549（不可误署智顗）、法藏《般若波罗蜜多心经略疏》T1712（法藏为疏作者，其中转引智顗一心三观；勿误认为智顗作该疏，也勿把所引义理直接当作法藏自创或华严自宗定论）、青目释《中论》T1564、吉藏《中观论疏》T1824（三论学者，非天台/华严），以及南传SN12.15若作比较时的界限。

请问：
- 您的专长是否覆盖[选择具体文本/课程]？若不覆盖，是否可只审其中一部分或推荐他人分别审？
- 可否就[附件中您同意审阅的每个模块各8题；写明模块ID、题号与版本哈希；未选模块不附]给逐题、具版本定位的书面意见，指出归宗、配句、异文和过度概括的问题？
- 是否同意在最终审定前审阅我们的修订回应和剩余分歧？
- 拟酬金/费率与时间为何？是否需要合同/发票？请披露宗派、机构、翻译项目商业关系及其他可能影响独立性的关系。
- 我们是否可在写明范围且非背书的条件下致谢或公开引语？未获同意的信息不会公开。

本信是征询，不是预约或承诺。即使您无法承接，我们也不会把沉默写为同意。谢谢。
[经核验的身份、联系方式、日期]
```

- **可按同意专长选择的模块（每模块各8题）：** T2-L1, T2-L2, T2-L3
- **版本与附卷说明：** 仅附收件人同意且在其专长内的模块；每个所选模块各8题，列明模块ID、逐题编号、原题版本哈希；不可把多模块合并成笼统的“附件8题”，T4-L3仅为候选范围而非新增问题集。

### MSG-EXPERT-T3-TIBETAN-ZH｜藏文语文学、藏传佛教思想史与具传承资格的审阅人（可分别约请）

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：由用户选择并核验专家当前官方联系方式；涉及T3-L3传承资格须另行确认，本包未发送
- 拟主题：【拟邀函·未发送】藏文学习材料候选范围、限制与传承资格审阅

```text
[专家姓名／称谓]您好：

我是[经核验的邀请人姓名]，代表[机构或明确说明的个人项目]。我们正在做藏传佛教相关学习材料的来源和教学边界准备，尚未编写高级实修课程，也尚未确定任何专家背书。

希望您先审查候选方向：
- T3-L2：84000的Toh 210《稻秆经》固定TEI作为中级阅读候选；区分经、印度注释、编辑者英译和未来教学改写。
- T3-L3：KVP公开PDF B444《The Light of Definitive Meaning》为19世纪Jamyang Khyentse Wangpo所著候选，含大圆满／宁玛术语、修行附录。我们关切该文本是否适合自修、何种先备、哪位作者/传承背景的教师有资格作审阅，以及应否仅限闭门或直接排除。
- 可另参考既有X0549/T1712及中观候选，但不将其等同藏传宗义。

请告知：(1) 您的学术与传承背景中，哪些范围可实际判断；哪些须由特定传承教师另行审？(2) 是否愿意审[选择 T3-L2 和/或 T3-L3；每个所选模块各8题并写明题号、原题版本哈希；B444候选范围问题不冒充新增课程题]并以版本定位逐题书面反馈，明确保留、纠正、拒绝与担忧？(3) 鉴于宗派、传承、灌顶／上师瑜伽及心理健康风险，哪些内容绝不适合公开自学，安全转介和闭门规则应如何设？(4) 费率、时间、COI、是否具名与可公开致谢。

我们不把学术教授视为自动具有传法资格，也不把具格教师的审阅视为学术史定论；可能需要分别聘任并保留分歧。若您不承接，请无须解释，谢谢。
[经核验的身份、联系方式、日期]
```

- **可按同意专长选择的模块（每模块各8题）：** T3-L2, T3-L3
- **版本与附卷说明：** 仅附收件人同意且在其专长内的模块；每个所选模块各8题，列明模块ID、逐题编号、原题版本哈希；不可把多模块合并成笼统的“附件8题”，T4-L3仅为候选范围而非新增问题集。

### MSG-EXPERT-T4-COMPARE-ZH｜跨传统中观／比较宗教学及文本教学目标专家（不含心理测量效度认证）

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：由用户选择并核验专家当前官方联系方式；本包未发送
- 拟主题：[Draft] Cross-tradition dependent-arising/emptiness teaching scope and observable learning aims

```text
[专家姓名]教授您好：

我是[经核验的邀请人姓名]，代表[机构或明确说明的个人项目]。我们在准备有限的佛教学习材料本地审阅，想邀请您判断下列范围是否在学术上可成立，而不是要求形成某一宗派统一答案。

- T4-L1／L2为已有草稿的历史哲学与问题探究单元，需审代表性、概念差异、论证与偏见；T4-L3尚未写成课程，只是候选范围。
- 候选材料：南传SN12.15；《中论》与青目释T1564；候选Toh210（84000英译）；B444（19世纪宁玛大圆满注释，非古印度论）；既有X0549（晚出因缘生起组天台注）和T1712（法藏华严疏，转引智顗）。T1564与T1824《中观论疏》不能互作同一文献。
- 希望您审：比较主题如何限定，哪些近似文句不宜并列，翻译和宗派预设如何标明，哪些文本需更专门学者而非您一人包办；并就文本教学可观察目标提出内容教学建议，指出何种表现可反映解释或论证，而非宗派赞许、语言流畅或宗教阶位。本次只邀请您审文本与比较教学内容；这不是心理测量效度认证，rubric的心理测量效度须另行约聘合格教育测量专家独立完成。超出专长之处请明确不回答。

可否告知是否愿意在[仅选择您专长的 T4-L1 或 T4-L2；每个所选模块各附8题并写明题号、版本哈希。T4-L3仅为候选范围，不冒充新增8题成稿]内书面审阅，逐项标记可判断/无法判断及保留意见；如需另聘南传或具格教师，是否推荐；您的费率、时间、利益冲突、署名与可公开致谢范围？感谢。
[经核验的身份、联系方式、日期]
```

- **可按同意专长选择的模块（每模块各8题）：** T4-L1, T4-L2
- **版本与附卷说明：** 仅附收件人同意且在其专长内的模块；每个所选模块各8题，列明模块ID、逐题编号、原题版本哈希；不可把多模块合并成笼统的“附件8题”，T4-L3仅为候选范围而非新增问题集。

### MSG-GOVERNANCE-ETHICS-SCOPE-ZH｜潜在伦理/IRB/隐私与法务责任方（仅作范围咨询草稿）

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：用户先确定法域、机构及拟从事活动，再核验其官方入口；本包未代发、未申请
- 拟主题：【范围咨询草案·未申请未发送】佛教学习材料内部审阅与未来的研究评价活动

```text
[伦理办公室/隐私/法务负责人]您好：

我是[经核验的申请人姓名]，所属[机构/独立项目说明]，拟在[司法辖区]开展[明确活动：仅内部审阅／未来真实成人学习与评分]。目前[尚未招募、未收集真实学习者数据／已有何数据]。

请先协助判定活动性质及所需审查：
1. 内部专家和律师审阅历史佛教文本、不接触学习者，是否属人类受试研究或需利益冲突/保密声明？
2. 未来成人自学者试用、情绪/宗教体验问卷、学习前后比较及人工语义评分，需哪种知情同意、伦理提交或豁免？
3. 宗教/心理健康数据、退出和删除、匿名化与人工评分保存各需何措施；是否可能涉及未成年人/强制参加？
4. 第三方学习平台、视频会议、AI/云供应商的DPA、跨境和AI培训风险如何评估？
5. 如需正式申请，请告知入口、表格/初始资料清单、时限与费用；我们不会把此咨询写成批准或豁免。

本邮件只是范围询问草稿，待发送人确认；当前未有真实用户活动。
[经核验的身份、联系方式、日期]
```

### MSG-EVIDENCE-RECEIPT-FOLLOWUP-ZH｜已实际提交外部材料并需要补充原件、授权范围或可核验信息的责任方

- 语言：`zh-Hans`；状态：`draft_not_sent`。
- 发送途径：仅在用户已实际收到外部材料后，由有权证据保管人核验回执/发件人再回复；本包未收到材料、未发送
- 拟主题：【收件确认与补充请求草案·未发送】请补充可核验原件、权限范围与适用范围说明

```text
[责任方姓名／角色]您好：

感谢您于[日期]通过[渠道]就[事项编号]提交[文件/回复摘要]。我们目前仅登记为[材料已收到，尚待核验／范围不足待补充]，不把它自动视为[项目清权、专家签署、伦理批准或验收通过]。

为便于由[证据保管人角色]核验，请补充：
1. 与原件一致的完整文件及可核验签名/发件身份，以及[日期、版本、页码/条款号]。
2. 您的权限基础；若您仅能转交，请告知有权答复的机构/人员与正式渠道。
3. 明确适用对象、地域、期限、用途（内部审阅／公开免费／未来收费）、是否允许改写/翻译/再许可、署名和撤回条件。
4. 若这是专家意见：请确认审阅的[草稿版本与逐题编号]，哪些为保留、纠正、拒绝或无法判断，以及是否同意具名/匿名引用。
5. 若这是伦理/法务/安全意见：请说明作出者是个人还是有权委员会/责任部门、所依据的法域与活动范围、是批准、豁免还是仅非正式范围意见。

若前述信息不属贵方权限，请直接说明或转交，无须勉强答复。我们不会把本邮件或任何草稿当作真实批准。
[经核验的发件身份、联系方式、日期]
```
