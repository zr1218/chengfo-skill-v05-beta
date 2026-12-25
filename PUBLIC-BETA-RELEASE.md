# GitHub 免费公开实验版发布步骤与发布实况

日期：2026-12-25。**本包已经过作者侧本地补齐与结构检查；项目所有者授权的免费、未审定社区实验版已实际上传至 GitHub，并在同一仓库、同一主分支上以新预发布继续维护。**

> **发布实况（晚于离线构建）：** 仓库为 <https://github.com/zr1218/chengfo-skill-v05-beta>（公开；`main`；Issues 与 Discussions 已启用）。
>
> | 预发布标签 | 状态 | ZIP 字节数 / 成员 | ZIP SHA-256 |
> |---|---|---|---|
> | [`v0.5.0-beta.1`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.1) | 首个冻结资产，不改写 | 1,001,009 / 135 | `646e39ad5e23b55a3d8c866e4666585dbf750534896eab5fbb8cbaef726b50f4` |
> | [`v0.5.0-beta.2`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.2) | 发布实况与入口修正 | 1,002,180 / 135 | `55845867da1189025ad4876dba6aa6767c69c953f5c00944346a2d9b86747b9f` |
> | [`v0.5.0-beta.3`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.3) | 修复公开文档断链；说明社区试读与作者复现的分界；新增无需工作区的 `reader-check` | 以该 Release 页与包外逐版构建报告为准（ZIP 不能自含自身哈希） | 同左 |
> | [`v0.5.0-beta.4`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.4) | 修复四项 V0.5 有限草稿的派生记录旧阻断残留；课程与来源证据未增删，状态仍 9 草稿／3 缺源／0 验收 | 1,016,573 / 136 | `ce40f3ba56d7ddc3dbd8b48ef8a364ef4a41bdc55de7ff4517d99405357c0b2d` |
> | [`v0.5.0-beta.5`](https://github.com/zr1218/chengfo-skill-v05-beta/releases/tag/v0.5.0-beta.5) | **当前包**：同步 T1-L2／T1-L3／T2-L2／T2-L3 正文当前状态说明，与派生记录对齐；0.4 与旧 M4 卷宗仅作历史快照，R1/R2/R4/R5 仍开放未核实 | 以该 Release 页与包外 `results/archive-build-report.json` 为准（ZIP 不能自含自身哈希） | 同左 |
>
> beta.1 与 beta.2 的公开附件均曾下载后重算，与本记录一致。下文第 3 节“创建远端、推送、上传”是首次发布的审计记录，已经完成，不再是待办；后续维护使用新标签并保留旧标签与旧资产。离线脚本本身仍不联网、不替用户推送，也不联系任何真人。

## 1. 授权范围与两个状态

项目所有者于 2026-12-25 明确要求：完成全部作者可做的本地工作，并在 GitHub 公开供社区测试；不把专家预签、项目清权或真实用户试用当作此次上传的阻塞。这授权的是**现有作者材料的免费公开实验版**，不是把作者稿认证为正式课程标准或专业教材。后续 beta.2、beta.3、beta.4、beta.5 仅做维护修正、入口说明、派生记录一致性修复与草稿正文状态口径同步，同样没有取得任何专家、权利方或真实学习者证据。

- **作者侧实验版：** `public-beta-readiness.json` 如为 `public_beta_ready=true`、`decision=ready_for_owner_github_upload`，且 9 份教学稿、3 份缺源简报结构通过，即可供所有者上传。当前是 **12/12、91 道新作者练习、128 条具体问题**；该判定是上传前的作者侧离线构建口径，不代表上线动作尚未发生。
- **正式课程标准：** `release-decision.json` 继续为 `blocked`，验收完成 0、真实专家签署 0、项目清权 0、真实用户/评分 0。实验版不得改写旧事实或把这几个数字写成已取得。

## 2. 取包后怎样检查

先分清读者身份——详细入口见 [README 的两条路径](README.md#两条路径社区试读与作者侧复现)。

1. **社区试读者（不需要代码，也不需要前序包）：** 从 Release 下载 ZIP，解压后直接读 Markdown。若想确认下载完整，在解压目录（任意机器，Python 3 标准库即可）运行：
   ```bash
   python3 chengfo.py reader-check
   ```
   它只核对静态文件与 `data/manifest.json` 的成员、字节数、SHA-256，并打印已记录的实验版/正式 blocked 边界；不需要 `--workspace`，不联网，不写文件，不重算作者数据，也不构成独立验收。**不要用作者命令做下载自检**；`test`/`validate`/`baseline` 会写 `results/` 日志，且依赖未随仓库发布的前序包。
2. **作者/维护者复现（仅原作者机器）：** 需要作者本机只读工作区 `/Users/ray/Documents` 中保留的前序 22 包与 M4-13 等只读证据，**这些前序包不随公开仓库发布**。离线结构重建、`test`/`baseline`/`validate` 等以 `--workspace` 指定工作区。若在普通克隆里把工作区换成空目录会因缺少 `/Users/ray/Documents/chengfo-v05-m4-13/data/version-ledger.json` 等原始证据而失败；这不是下载损坏，也不影响社区试读。完整重建命令：
   ```bash
   python3 chengfo.py all --workspace /Users/ray/Documents
   ```
   该命令会重写本地 `results/` 与候选 ZIP，仅在作者机器由维护者运行。工具只读工作区、不联网。
3. 人工打开 [README](README.md)、[作者补齐报告](docs/local-completion/LOCAL-COMPLETION-REPORT.md)、[试读者指南](docs/GITHUB-BETA-TESTER-GUIDE.md)，确认页面明显标明**免费、实验性、未审定**，且没有推荐具体诊所/专家/机构或宣称其认可。
4. 公开仓库保持目录结构与 Markdown 可访问：三个入口、9 个模块、3 个缺源简报和缺口索引均在其中；`results/` 的最终验证报告随 Release 说明或包外记录留档（它不是专业认证）。

## 3. 首次发布的审计记录（已由所有者授权并完成）

1. 登录自己的 GitHub 账户创建仓库：`chengfo-skill-v05-beta`，描述写明“成佛 Skill V0.5 作者侧免费公开实验版，未审定、非正式认证，欢迎反馈”。已设为公开并按授权范围供社区测试。
2. 首次发布使用 `v0.5.0-beta.1` 标签与预发布标识，提交说明 `Author-side experimental beta: 12 supplements/briefs, 91 exercises, pending community feedback. Formal V0.5 blocked.`。旧候选与旧 ZIP 未被覆盖。
3. 已上传冻结 ZIP 并保留目录结构；`__pycache__`、`.DS_Store`、重复 ZIP 与作者机器私有文件未作为公开正文。ZIP SHA-256 同时写在该 Release 说明与包外报告，避免只存在于包内。
4. 仓库设置：README 为首页；Issues 收集反馈，Discussions 讨论开放问题；未启用付费、赞助承诺、自动联系或招募。作者原创稿与第三方来源的许可是两件事：**不得用单一仓库许可证覆盖或改写第三方原文/译本各自条件**。本构建不提供法律意见。
5. 每次发布记录仓库 URL、可见性、tag、commit、上传时间、ZIP SHA-256 与实际启用的反馈入口。这些是外部动作记录，不能写成已完成专家审阅或学习效果；旧标签、旧资产与旧记录不回填。

## 4. 社区如何测试与反馈

试读者先看 [试读者指南](docs/GITHUB-BETA-TESTER-GUIDE.md)。反馈聚焦：表述不清/可能的义理误读、练习参考答案歧义、来源定位或署名/许可问题、无障碍与阅读负担、需要哪些新的真实来源、哪些内容应优先请具资格人士核对。可复制模板见指南。也可在 [Issues](https://github.com/zr1218/chengfo-skill-v05-beta/issues) 报告具体错误，在 [Discussions](https://github.com/zr1218/chengfo-skill-v05-beta/discussions) 讨论开放问题。

GitHub 的 star、浏览、下载、普通评论都是真实网络互动（若实际发生），但不等同于真实专家审阅、正式权利清证、临床安全验证或学习效果。收到反馈后标日期、模块、版本、原文位置、建议与是否需要合格来源；修订后保留旧版本和变更原因，不能追认过去已有专家签署。不要公开可识别个人信息、健康隐私、未成年人资料或未获同意的聊天截图。

## 5. 真实世界的可选后续

链接已可交给社区自愿测试；不需要等待本会话或逐包复验，也不要求试读者运行作者侧命令。如果之后要追求更高质量/正式 V0.5：

- 专家审阅：使用 [集中外部清单](docs/external-preparation/CENTRAL-EXTERNAL-CHECKLIST.md)、[问题包](docs/external-preparation/REVIEW-QUESTION-PACKET.md) 与 [真人最终清单](docs/local-completion/REAL-PERSON-FINAL-HANDOFF.md)。真实收到的意见要保留身份范围、日期、许可与原件；未收到仍为 0。
- T3-L2/T3-L3/T4-L3：拿到实际合格且许可允许的版本/注疏/研究后另立版本，作者审校、试点再考虑补课；当前只提供方法和需求简报，不用搜索摘要冒充课程。
- 评测与权利：真实模型、独立人工语义评分、学习效果、清权/法律意见等按新同意和证据另记。未真实开展前不许声称有数据。

**一句话：免费、未审定的公开实验版已上线并持续维护；作者侧本地补齐与结构检查完成，正式 V0.5 专业认证仍保持 blocked。**
