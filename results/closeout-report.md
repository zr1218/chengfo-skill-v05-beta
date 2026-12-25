# 成佛 Skill V0.5：作者侧本地补齐与 GitHub 公开实验版构建结果

日期：2026-12-25　作者稿层状态：**author_local_supplement_pending_expert_review**　离线构建判定（当时快照）：**ready_for_owner_github_upload**

## 一、当前交付判定

- **本地作者侧工作已经收齐：** 9 个有限内部草稿模块各有教学补齐稿，3 个缺源模块各有缺口与作者方法准备简报；共 12/12 份文件通过七节、状态、原目标/unit ID、证据 ID 和计数结构检查。
- **公开实验测试版：** 项目所有者已在 2026-12-25 明确指定在 GitHub 免费公开供社区测试，不再等专家预签或真实试用才发布。本离线构建只检查并封包公开实验版材料，不联网创建仓库、推送、联系任何人或收费；公开 Beta 已由所有者授权上线，实际发布实况见 [PUBLIC-BETA-RELEASE.md](../PUBLIC-BETA-RELEASE.md) 与 GitHub Releases 页。旧 `beta['decision']` 与 `public-beta-readiness.json` 的 `ready_for_owner_upload` 是**离线构建时的判定口径**，不是对 GitHub 当前状态的实时查询。
- **材料数量：** 新增作者练习 **91** 道，面向专家/权利方或方法反馈的具体问题 **128** 条。它们是作者教学编写稿，尚未经过专业逐条审定，不是已验证题库或标准成绩。
- **没有冒充正式完成：** 正式课程标准仍为 `blocked`，`v05_complete=false`、`release_authorized=false`、正式冻结未授予、验收通过 0。公开实验版明确标注未审定、免费测试、非正式认证；两者不是同一个发布决定。

## 二、保留了哪些事实

- 模块口径：9 个有限内部草稿、3 个 `blocked_source`、0 个验收完成；10 个草稿单元、37 个作者列出目标（口径未统一，非达标率）。新增作者稿没有改原 module/unit/objective 计数。
- 来源与权利：统一观察 26 条；项目清权 0、已核授权记录 0；11 份来源见证哈希、28 个文本锚点通过。可读、哈希通过或归档不等于获得再分发/翻译/改编许可；第三方材料仍受各自许可与引用范围约束。
- 真实模型与学习活动：36 个模型槽均 `not_run`；真实模型运行 0、付费调用 0、真实人工语义评分 0、真实用户十类活动 0。本地自测、模板、合成检查与作者参考答案没有计入真实模型或真人结果。
- 专业签署与合作：真实专家签署 0；没有联系方式发送、专家委托、项目清权或真实用户资料。公开 GitHub 后可自愿收到的意见将按新版本、日期和许可留痕，不能回填为过去已取得；下载/点赞不等于专家签署或学习效果。
- 既有技术审计：52 道旧草稿题证据引用可解析；6 个作者构造伪引控制明示 `FABRICATED`；9 个合成机械探针不是语义评分或安全效果；6 条安全边界为作者草案。全部真实有效性仍待相应证据。

## 三、公开 beta 的边界

读者看到的是作者为社区测试准备的未审定教学稿：可反馈哪段不清楚、哪里可能误读、练习是否歧义、哪项需要具资格专家、如何改得更有用。它不是权威佛法教材、正式大学学分课程、心理治疗/危机服务、医疗法律建议或“开悟/疗效”承诺。碰到现实健康、法律、危机或重大决定，应转向当地合格专业人员。已观察来源按其实际条件署名/标注；公开实验版免费，不冒称商业授权或权利清证。

## 四、以后可以继续做、但不阻止公开 beta 的改进项

- 专家、权利方、真实评测与真实学习者如自愿参与并正式同意，可按 [集中外部材料](../docs/external-preparation/CENTRAL-EXTERNAL-CHECKLIST.md) 与 [后续专业协作清单](../docs/local-completion/REAL-PERSON-FINAL-HANDOFF.md) 另立记录；它们是提高质量的可选证据，不是此次实验版发布的前置。
- 社区反馈可直接开 GitHub Issues/Discussions（由所有者启用）；已有作者练习可在收到真实反馈后修订，原版本保留。收到真实纠正不得伪称已由权威审定，但应记录、核对、感谢和更新。
- 未来补齐 T3-L2、T3-L3、T4-L3 需要实际合格来源与作者新稿；不能用网络摘要、常识或当前缺源简报充当课程。

## 五、可复核入口

- [GitHub 公开实验版说明](../README.md)、[所有者发布步骤](../PUBLIC-BETA-RELEASE.md)、[试读者指南](../docs/GITHUB-BETA-TESTER-GUIDE.md)
- [模块补齐索引](../docs/local-completion/COURSE-EXPANSION-INDEX.md)、[作者稿报告](../docs/local-completion/LOCAL-COMPLETION-REPORT.md)
- 机器读数：`data/public-beta-readiness.json`、`data/local-completion-summary.json`、`data/local-completion-module-review.json`、`data/package-summary.json`、`data/manifest.json`。其中 `package-summary.json` 的当前模块/课程口径取自 V0.5 真相表与本地补齐摘要，`recorded_scope` 标明为离线构建快照。ZIP 构建报告与独立临时解压复验记录只保存在作者构建存档，不随公开仓库分发；下载发布资产后可在本地运行 `python3 chengfo.py reader-check` 校验静态清单。

本构建结果由同一作者侧离线程序生成；它是工程/内容结构结论，不是独立验证或真实世界认证。
