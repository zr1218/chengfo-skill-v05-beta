# 外部证据接收与复验协议

当前登记：所需外部工作流 **15** 项；已收记录 **0**；已核验记录 **0**。空记录是诚实状态，不能为凑数填入模板或DSH拟稿。

## 真实性与授权：四个不同问题

证据真实性、签署人身份、授权权限和文件字节完整性是四个不同问题；SHA-256只证明字节未变，不证明谁签署、是否有权限或其陈述为真。

- lead_or_unverified：只有转述、截图、显示名、搜索摘要或未认证邮箱；不得关闭事项。
- received_for_verification：收到可保全原件、完整headers/附件、原始验证结果、时间戳和收件链；身份、权限与内容仍待核验。
- verified_valid：有与风险相称的签名/原件/独立回拨或机构核验记录，签署人与权限链已核实，范围、地域、期限、版本及条件均适用。
- expired_or_limited_or_rejected：过期、范围不足、撤回、不一致、权限不明或拒绝；不得当作通过，按需要补证或隔离。

以下任一单项都不足以关闭事项：

- 邮件显示名、发件地址、SPF/DKIM/DMARC通过、转发截图或自动回执
- 仅有文件SHA-256、时间戳或自己生成的签名
- 空白模板、DSH拟稿、合成演练、个人自评、候选专家公开资料

## 接收前

1. 由用户决定联系对象、合法发件身份、法域和预算，留下书面批准及实际指派。
2. 核验收件方/签署人的权限、本人身份、当前角色、COI、日期、版本与范围；不把候选人、自动回执或退订当作专家许可或签署。
3. 保留原始邮件 headers/正文、表单回执、签署 PDF/合同原件，计算文件 SHA-256；对私人联系资料限制访问、去标识后再写入可公开摘要。不要本包直接存真实回执。

## 每份回执必须记录

- 稳定记录ID、对应外部事项ID、原件路径/保管人/哈希/收到时间、原件语言与是否签名。
- 授予方/签署人、权限依据、发件/签署时间、有效期、地域、适用文本版本及范围（内部/公开免费/收费，复制/改编/翻译/AI/API等）。
- 收费/分成/署名/再分发/审计等条件；任何拒绝、限制、待澄清或允许撤回的条款。
- 真实专家SOW、COI、逐题且带版本定位的签署意见及具名/引语同意；不得由DSH代填或覆盖不同意意见。
- 核验状态：`received_unverified`、`verified_valid`、`clarification_required`、`expired_or_limited`、`rejected`；谁核验、何时、为何。只有 `verified_valid` 且范围匹配才可能影响对应门槛。

## 机器记录 schema（待收到真实记录后逐条填写）

版本：`chengfo-v05-evidence-record/1.1`。必需字段：`record_id`, `action_ids`, `status`, `claimed_sender_or_signer`, `received_at`, `custodian`, `source_file_path`, `file_bytes`, `file_sha256`, `original_language`, `authenticity_signals`, `sender_identity_checked`, `authority_checked`, `scope`, `valid_from`, `valid_until`, `territory`, `version_bindings`, `conditions_and_restrictions`, `withdrawal_or_rejection_terms`, `verifier`, `verified_at`, `verification_notes`。

真实性信号字段：`original_headers_and_attachments_preserved`, `email_authentication_raw_results_SPF_DKIM_DMARC`, `signature_validation_or_wet_ink_original`, `independent_callback_or_registry_record`, `authority_chain_verified`。

版本绑定字段：

- bundle_id_and_sha256
- module_or_lesson_id_and_version
- question_id_and_original_question_sha256
- rubric_id_or_field_id_and_sha256
- source_id_and_source_version_or_sha256
- model_id_provider_prompt_rubric_dataset_versions_for_model_evaluation
- scope_territory_validity_and_conditions

**失效规则。** Any change to a signed/reviewed module draft, question, source version, rubric field, model/prompt/dataset or scope invalidates the prior verification for the changed artifact; record the delta and obtain re-review/release as appropriate. A verification is valid only for the exact version hashes and scope listed.

## 可接受证据

- 许可、合同、授权或明确拒绝：保留完整原件及附件，按风险核验可验证电子签名/证书与可信时间戳，或湿签原件并经独立官方渠道回拨、机构核验签署人身份和授权链；邮件显示名或文件哈希本身不是签署证明。
- 实际签署的SOW、COI、逐题意见及署名/引语同意：审阅表须列模块ID、逐题ID与原题哈希、来源版本哈希、范围、期限和bundle SHA-256；保留真实意见（包括不同意）及其逐字记录，DSH不能代填或改写。
- IRB/REB批准、豁免或正式范围判断，以及知情同意、隐私/安全评估等由有权责任人形成的原件；须核验出具机构、版本、适用地域、有效期和覆盖的数据/试用活动。
- 真实学习者同意的试教、任务、人工语义评分原始与汇总记录、评分员资格/独立性、编码本、信度与分歧仲裁、负面结果和独立分析报告；合成演练、空白模板或作者自评不算。
- 带完整原始headers/正文/附件且保留SPF、DKIM、DMARC原始验证结果的邮件，以及带来源时间/提交内容的表单回执：可作来件线索、佐证或送达证明，但未核验发件身份、权限与具体意思时不能单独关闭事项。
- 用户自身书面授权、预算批准及实际委任/指派记录：应有可核验来源、金额/范围上限、日期、被委派主体与权限；用户决定不等于外部专家或权利方同意。

## 拒收、隔离或需补证

- DSH草稿、模板、未发送的消息、自己构造赞同意见、以搜索摘要冒充书面许可
- 仅显示名、未认证邮箱、转发截图、无原始headers/附件的邮件，或无签名核验/独立渠道确认的身份与权限声明
- 无发件人/日期/原件/签名，权限人越权、范围不覆盖实际用途、要求未满足或过期
- 不一致、重复、无法核验、伪造或疑似模型合成的‘人工’反馈
- 把某位专家或学术头衔写成代表整个宗派/传承资格；或未经同意公开联系方式/意见

## 收到之后的升级边界

真实材料也须由有权限的责任方核验其真实性、范围、是否仍有效及是否适用于目标课程版本；不能仅以“收到”字样把模块或项目改完成。任何修订形成新候选/新版本，不覆盖冻结0.5.1；需独立技术复核、责任签署和实际伦理/法律/安全/测量结论。本轮未收到、未核验；不得自动宣发或联系。
