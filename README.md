# 成佛 Skill V0.5｜作者侧本地补齐 + GitHub 免费公开实验版（已发布）

日期：2026-12-25。**作者可完成的本地材料已经补齐；项目所有者授权的免费公开实验版已实际上线，本页随仓库主分支维护。**

> **请分清两个状态。** （1）**公开实验版**：作者教学稿、练习和来源边界材料已收齐，供社区免费试读、指出误读、报告问题和提出修订建议；不需要先取得专家预签、项目清权或真实用户数据。（2）**正式 V0.5 课程标准**：仍未通过专家审阅、权利清证、真实模型/人工评测和真实用户验证，`release_decision=blocked`、`v05_complete=false`、`release_authorized=false`、验收完成 0、正式冻结未授予。本实验版不把作者稿宣称为专业审定教材、正式课程标准、心理治疗或效果证明。

## 实际发布与反馈入口

- **公开仓库：** <https://github.com/zr1218/chengfo-skill-v05-beta>（公开；Issues 与 Discussions 已启用）。
- **已发布预发布（标签与资产各自封存，旧版本不移动、不改写）：**
  - **最新维护版 [`v0.5.0-beta.5`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.5)**（当前包）：同步 T1-L2、T1-L3、T2-L2、T2-L3 四份草稿正文中的状态说明，区分当前派生记录与 0.4/旧 M4 历史快照；保留 R1/R2/R4/R5 为开放未核实，不改变 9 草稿／3 缺源／0 验收或任何真实世界门槛，课程内容、来源证据与练习未增删。ZIP 字节数与 SHA-256 以该 Release 页及包外 `results/archive-build-report.json` 为准。
  - [`v0.5.0-beta.4`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.4)：修正四项 V0.5 有限草稿在派生真相表与模块跟踪表中的旧 `blocked_source` 阻断残留。
  - [`v0.5.0-beta.3`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.3)：修复公开文档断链，补上“社区试读不需要代码/前序包”的说明，并新增无需工作区的 `reader-check` 静态包自检。
  - [`v0.5.0-beta.2`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.2)：更新发布实况与反馈入口，ZIP **1,002,180 字节、135 个成员**，SHA-256 `55845867da1189025ad4876dba6aa6767c69c953f5c00944346a2d9b86747b9f`。
  - [`v0.5.0-beta.1`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.1)：首个冻结资产，ZIP **1,001,009 字节、135 个成员**，SHA-256 `646e39ad5e23b55a3d8c866e4666585dbf750534896eab5fbb8cbaef726b50f4`。
- **本页更新：** 仓库主分支上的发布实况与入口修正作为后续维护提交保存。每个附件的 SHA-256 以对应 Release 页说明和下载后重算结果为准；ZIP 内不能自含自身哈希，包外 `results/archive-build-report.json` 记录当前构建。
- **反馈：** 可在 [Issues](https://github.com/zr1218/chengfo-skill-v05-beta/issues) 报告具体错误或提出修订，在 [Discussions](https://github.com/zr1218/chengfo-skill-v05-beta/discussions) 讨论开放问题。提交前先读试读者指南；不要公开个人健康资料、未成年人信息、联系方式或未获同意的截图。真实反馈只有实际收到并保留原始记录后才计入。

## 当前可核读数

| 项目 | 当前值 |
|---|---|
| 12 模块 | 9 个有限内部草稿模块各有作者教学补齐稿，3 个缺源模块各有来源与作者方法简报；12/12 文件通过结构与边界检查 |
| 既有课程底稿 | 10 个草稿单元、37 个作者列出目标；口径未统一，不是达标率 |
| 新增作者稿 | **91 道作者编写练习**、**128 条给专家/权利方/方法反馈的具体问题**；未经验证，不计为标准测验或专家结论 |
| 缺源模块 | T3-L2（藏传中级）、T3-L3（藏传高阶）、T4-L3（比较与论证）仍为 `blocked_source`，本轮没有伪造课程、译文、引文或新目标 |
| 来源资产 | 11 份来源见证哈希、28 个文本锚点通过定位核对；统一观察 26 条来源，项目清权 0、已核授权记录 0；公开可读不等同于项目完成清权 |
| 真实活动 | 36 个模型槽 `not_run`；真实模型运行、付费调用、独立人工语义评分、真实学习者十类活动均为 0；真实专家签署 0 |

机器读数以 `data/public-beta-readiness.json`、`data/local-completion-summary.json`、`data/local-completion-module-review.json` 和 `data/package-summary.json` 为准。它们是作者侧离线结构检查，不是独立专家或法律意见。其中 `public-beta-readiness.json` 的 `status`/`decision` 与 `package-summary.json` 的 `status` 都是**离线构建时的判定快照**（`recorded_scope: offline_build_snapshot`），不代表 GitHub 的实时状态；`package-summary.json` 的模块/课程口径取自 V0.5 真相表与本地补齐摘要，实际发布标签、资产与追改记录见 [公开 Beta 发布记录](PUBLIC-BETA-RELEASE.md) 与 [Releases](https://github.com/zr1218/chengfo-skill-v05-beta/releases)。

## 试读与可做的事

- **读者：** 先在 [GitHub 试读者指南](docs/GITHUB-BETA-TESTER-GUIDE.md) 看阅读安全和反馈边界，再从 [模块补齐索引](docs/local-completion/COURSE-EXPANSION-INDEX.md) 与本目录 `docs/local-completion/modules/` 进入 9 个模块；3 个简报在 `docs/local-completion/source-gaps/`，它们不是课程。
- **教师/陪伴者（概念与边界草案）：** [教师与评价指南](docs/local-completion/TEACHER-ASSESSMENT-GUIDE.md) 只供理解作者稿的形成性用法，不提供资质、临床能力或真实课堂授权。
- **真实专家、权利人、独立评测者或学习者如日后自愿参与：** [集中外部材料](docs/external-preparation/CENTRAL-EXTERNAL-CHECKLIST.md) 与 [真人最终收尾总清单](docs/local-completion/REAL-PERSON-FINAL-HANDOFF.md) 提供可选的质量改进/证据路径。它们不再是此次实验版的上传前置。实际联系、授权、签署、评分、招募尚未发生，不能写成已有。
- **项目所有者与后续维护者：** [公开实验版发布步骤](PUBLIC-BETA-RELEASE.md) 保留为发布审计记录；其中“创建仓库、首次上传”的历史步骤已经由项目所有者授权在本会话实际完成。后续发布使用新的预发布标签并保留旧标签与资产，不覆盖首个冻结版。收到的真实反馈另按日期、版本和原件留痕。

## 两条路径：社区试读与作者侧复现

### A. 社区试读者（不需要运行代码，也不需要作者的前序包）

克隆或下载后直接读 Markdown 即可；试读者不需要任何前序包、原始工作区或环境配置。想确认下载完整，可在仓库根目录（任意机器、Python 3 标准库即可，**不需要 `--workspace`**）运行：

```bash
python3 chengfo.py reader-check
```

它只核对包内静态文件与 `data/manifest.json` 的成员、字节数和 SHA-256，并打印公开实验版与正式 `blocked` 的边界摘要；不重算作者数据、不联网、不写文件，也不是独立验收。只想阅读的话可以跳过。

### B. 作者/维护者复现（依赖作者本机只读工作区，不是试读者前置）

以下命令是作者机器上的工程复现入口，默认只读工作区 `/Users/ray/Documents` 中保留的前序 22 个包与 M4-13 等只读证据，**这些前序包不随公开仓库发布**。在普通克隆中用空目录运行会因缺少 `/Users/ray/Documents/chengfo-v05-m4-13/data/version-ledger.json` 等而失败；`test`/`validate`/`baseline` 还会改写本目录 `results/` 的运行日志。因此社区试读者与只读浏览者无需运行，也不要把它当作下载自检——下载自检用上面的 `reader-check`。所有子命令共用同一 `--workspace`。

```bash
cd /Users/ray/Documents/chengfo-v05-local-completion-candidate
python3 chengfo.py --workspace /Users/ray/Documents public-beta
python3 chengfo.py truth --workspace /Users/ray/Documents
python3 chengfo.py test --workspace /Users/ray/Documents
python3 chengfo.py baseline --workspace /Users/ray/Documents
python3 chengfo.py validate --workspace /Users/ray/Documents
python3 chengfo.py manifest --workspace /Users/ray/Documents
python3 chengfo.py archive --workspace /Users/ray/Documents
python3 chengfo.py all --workspace /Users/ray/Documents
```

| 命令（作者机器） | 行为 |
|---|---|
| `reader-check` | 社区侧静态包自检，不需要工作区、不写文件（任意机器均可运行） |
| `public-beta` | 输出**当前作者侧实验版**是否结构齐备（离线构建口径：ready_for_owner_github_upload），以及正式 blocked 状态 |
| `truth` | 输出 V0.5 机器事实表（正式状态仍 `blocked`） |
| `test` / `baseline` | 离线测试；核对旧 22 包/77 行只读基线 |
| `validate` | 重算、核对生成数据、公开实验版边界与 manifest |
| `manifest` / `archive` | 生成静态清单、确定性 ZIP（包外写 SHA-256）及归档校核 |
| `all` | 重建、测试、基线、验证、报告、归档、全新临时目录解压复测 |

内部重建数据可运行 `python3 -c 'import chengfo; chengfo.write_data_files("/Users/ray/Documents")'`。不要手改复算数据或篡改旧包。

## 公开实验版的最低真实边界

1. 免费、明确实验性/未审定；不冒充具资格专家、学术机构、临床或法律服务，不保证开悟、心理健康、学习成效或任何疗效。
2. 教导性内容只按已观察来源的有限证据与作者编写内容呈现；不重新分发不允许的长引文、译文或整份材料。第三方许可按各来源原声明处理，项目清权/法律意见未取得。
3. 形成性练习是作者稿，没有真实难度、评分一致性或标准化数据；普通反馈、GitHub 反应与下载量都不是专家签署或学习效果。
4. 如涉及现实健康危机、自伤他伤、虐待、医疗、法律或重大决定，应联系当地合格专业人员/紧急机构或可信任支持者，不把本实验版当作应急服务或诊断工具。
5. 旧候选、既有 M1–M4-13 包、旧 ZIP 与冻结基线不改；本次为新独立候选版本。

## 结果与局限

- [作者侧补齐报告](docs/local-completion/LOCAL-COMPLETION-REPORT.md)、[当前构建结果](results/closeout-report.md) 提供人读说明；机器报告在 `results/`。
- 当前结论只覆盖作者可做的本地材料、结构检查和诚实发布标注；它不赋予专业资格、不取得真实世界证据，也不声称内容已穷尽改进。社区反馈可成为下一修订版本的实际输入。
