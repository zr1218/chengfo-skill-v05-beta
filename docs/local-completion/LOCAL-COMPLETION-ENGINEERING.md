# 本地补齐的工程说明、验证边界与复现

日期：2026-12-25。对象：`chengfo-v05-local-completion-candidate.zip` 对应的作者工作候选。**作者侧本地材料已补齐，项目所有者已授权免费 GitHub 公开实验测试版供社区反馈；这不是正式冻结、最终验收、专业审定或法律意见，正式课程标准仍为 blocked。** 当前发布边界见 [公开实验版说明](../../PUBLIC-BETA-RELEASE.md) 与 `data/public-beta-readiness.json`。

## 1. 本轮做了什么（作者工作，不是替代外部证据）

1. **9 个已有草稿模块**：在保留原课程稿/证据/来源边界的前提下，各新增一份独立作者补齐稿，围绕原有 draft units 与 author-drafted objectives 补学习步骤、作者编写的情境练习、形成性检查、陪伴者提示、参考答案与量规**草案**，列出需具资格专家具体裁定的问题。文件在 `docs/local-completion/modules/<module>.md`。每个目标仍绑定原证据 ID，不制造新引文、来源许可或已验证的教义结论。
2. **3 个缺源模块**：`T3-L2`、`T3-L3`、`T4-L3` 各新增一份来源缺口简报（`source-gaps/<module>.md`），说明取得什么合格来源、怎样审校、哪些候选不能冒充模块来源，以及不依赖该来源可先做的空白准备。**没有新课程稿、没有新目标、没有把它们变成 draft。**
3. **跨模块文档**：本地补齐总报告、模块索引、教师/评价/安全指南、真人最终收尾清单。教材作者稿与真人责任分开：所有模板、清单、准备稿不等于已完成事项。
4. **真实性与统一入口**：新候选继承全部旧包只读基线与来源审计脚本，新增本地补齐检查、证据/外部准备汇总、ZIP、manifest、SHA-256、独立解压复测及 Obsidian 只追加同步。

## 2. 机器可核的当前真相（不随文档夸饰变化）

- 真实基线：22 个前序工作包、ZIP 字节数/成员数/SHA 原样保留，旧记录和 M4-13 DSH 复跑输出不改。
- 12 模块：**9 个 `limited_internal_draft_not_for_learners`，3 个 `blocked_source_no_course_draft`，0 个验收完成**。
- 既有计数：**10 个草稿单元、37 个作者列出目标**；37 是口径混合的作者编写目标，不是统一达标率，也不是专家认证目标或学习效果。
- 外部观察：**26 条统一观察，14 条文字定位核对，0 个项目清权**；公开可读不等于可改编/商用；新补充来源中 T0251 仅为受限/背景用，不冒充新教材。
- 真实活动：**36 模型槽均 `not_run`、模型调用 0、付费调用 0、真实人工语义评分 0、真实试用未启动、十类真实活动均为 0、真实佛学专家签署 0、项目权利清关/授权 0、真实用户数据 0**。
- 治理：伦理、隐私、法务、临床/宗教安全、平台收费与发布授权均未落实；**V0.5 未完成、发布 `blocked`、整项验收 0、正式冻结未授予、不启动 M4-14**。
- 计数口径：9+3=12；原 5+7=12 是 V0.5 深化前，不得沿用旧值描述本轮；10 units/37 objectives 没有因新增作者稿而改；新增练习/检查数量在汇总中独立列示，不混作作者列出目标。

## 3. 本地补齐稿的判定规则

`scripts/local_completion.py` 对每份作者补齐稿检查：

- 文件必须存在、非空，固定七节在且按顺序出现；声明标签为 `author_local_supplement_pending_expert_review`。
- 必须明确“不是验收、不可用于真实用户教学/发布”以及 `blocked`/未完成等边界。
- 每个既有 `draft_unit_id` 有对应小节；每个既有作者目标 ID 均出现；新增练习 ≥8、具体专家待决问题 ≥5。
- 引用的证据 ID 必须来自该候选已观察证据清单，不允许把练习、模板或推测伪装成新来源证据；作者编写内容有可识别声明。
- 三个缺源模块只能有七节来源简报：不得新增课程、unit 或 objective，不得描述为“可教学草稿”，问题必须具体，状态为 `blocked_source`。
- 自检只证明“结构规则满足、边界标识和可追溯 ID 没有缺失”，**不能证明内容正确、教义权威、适配年龄/创伤、测量效度、法学许可或真实学习效果**。任何此类结论均需相应真人。

新增跨文件审计要求：本地报告和模块索引中实际列出的文件集合、个数、字节/SHA/练习数量与作者稿与汇总 JSON 一致；外部准备文件完整；旧基线包与 manifest 未改；测试只验证本地工程师自定的不变式，不能用自己的“全绿”推导成最终验收。

## 4. 已验证与未验证必须分开

已运行/将由 `results/` 报告的真实本地检查：Python 编译；模块补齐稿七节/引用/数量自检；旧 48 项测试 + 本轮新增本地补齐与边界测试；`validate`；对 22 个既有前序包和旧基线只读核验；对前序及本轮 ZIP 的归档路径/成员/SHA 检查；独立解压到新目录后在新目录重跑 `chengfo.py test/validate/baseline/all --workspace <前序只读工作区>` 并核对候选自身完整性与 SHA。结果详见 [本地补齐报告](LOCAL-COMPLETION-REPORT.md)、`results/` 和 `MANIFEST.json`。

**未验证（保持 0/未启动）：** 受聘专家对教义、译文、传承与分级是否适切的审阅；任何来源对目标用途的许可；真实专家签署；真实模型输出或付费调用；独立人工语义评分和效度；经伦理批准的真人试点与真实学习活动；临床/危机转介有效性；平台、收费、未成年人、法律合规；独立复验、正式冻结和最终验收。

## 5. 设计取舍与禁止捷径

- **宁缺毋假：** 缺源三模块不伪造课程以凑 12 份。对缺源模块写的是准备材料，故保留它们 `blocked_source` 状态。
- **新增稿不覆盖旧稿：** 旧 M 包、旧 V0.5 证据、旧冻结/任务基线、M4-13 复跑输出都不改；新补充为后续可追溯文档。修改旧模板的表达时保留 `applied_*`、批准字段、历史计数与“未发送/未批准”事实，不用编辑文字来制造证据。
- **计划文件不是现实：** `data/external-preparation/` 中的候选、问题、模板、预算情景和回执表均被原样保留为未执行状态。新“已补”只指本地作者稿、清单、工程自检与交付说明。
- **模型/探针不是人类：** 任何本地自动检查、DSH 写作、合成流程、示例评分、作者参考要点均不进入真实评分/真实活动计数。
- **当前边界：** 正式课程标准发布、专业认证与验收保持 `blocked`；所有者已明确授权把现有作者材料作为**免费公开实验版**放到 GitHub 接受社区测试，不再等专家预签或真实试用。离线构建仍不收费、不招募、不联系专家/机构、不进行付费模型调用、不启动 M4-14，也不把待真人清单写成已派人。以后真实参与的专业审校/权利确认/评测属可选质量改进证据，见 [真人最终收尾总清单](REAL-PERSON-FINAL-HANDOFF.md)。

## 6. 统一入口（保持同一 `--workspace`，重复运行幂等）

在候选解压目录运行；`--workspace` 始终传 22 个既有前序工作包所在父目录（这里为 `/Users/ray/Documents`），不要改指新候选，也不要在脚本内写死文件系统路径：

```sh
python3 chengfo.py test --workspace /path/to/readonly-predecessor-workspace
python3 chengfo.py validate --workspace /path/to/readonly-predecessor-workspace
python3 chengfo.py baseline --workspace /path/to/readonly-predecessor-workspace
python3 chengfo.py acceptance --workspace /path/to/readonly-predecessor-workspace
python3 chengfo.py manifest --workspace /path/to/readonly-predecessor-workspace
python3 chengfo.py archive --workspace /path/to/readonly-predecessor-workspace
python3 chengfo.py all --workspace /path/to/readonly-predecessor-workspace
```

- `test` 跑本地工程/数据不变式与作者补齐结构自检；`validate` 核 manifest；`baseline` 对旧基线/包做只读检查；`acceptance` 汇总验收与 blockers；`manifest` 重算归档清单；`archive` 打包；`all` 按序整合。具体退出码、环境与测试详情以本候选 `README.md` 和实测结果为准。
- `all` 的设计语义是“本地再验证/构建”，不是授予验收。即使工具退出 0，`data/acceptance-matrix.json` / 最终判定仍 `blocked`、`v05_complete=false`、`final_project_acceptance=false`。
- 独立复测应复制 ZIP 到另一个新目录解压再执行，保持原 ZIP 和只读前序不变；用候选清单中的 SHA-256 核验所测字节一致。如复验发现失败，保留原结果并修复后重打新哈希，不覆盖旧失败报告。

## 7. 交付与后续

本轮交付包括候选 ZIP、SHA-256、manifest、本地测试/验证/基线/验收结果、作者教程、缺源简报、集中外部清单与本轮 Obsidian 追加记录。任何后续补料或外部原件都应按新批次追加，不改历史冻结/任务基线，不把当前作者稿自检回填为专家通过。
