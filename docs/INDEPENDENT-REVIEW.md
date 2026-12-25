# 最终独立复验与干净目录复跑

本文件是给下一独立复核者的操作清单；作者侧自测通过不等于最终验收。复核者应先在新的空目录解压 ZIP，不信任候选目录中既有 `results/`，不改原件；建议记录主机 Python/OS 版本、UTC 时间、每步输出与退出码。

## 1. 独立身份

从包外向用户/提交方获取候选 ZIP 的预期 SHA-256、字节数、接收时间；校验：

```bash
shasum -a 256 /Users/ray/Documents/chengfo-v05-completion-candidate.zip
unzip -t /Users/ray/Documents/chengfo-v05-completion-candidate.zip
unzip -l /Users/ray/Documents/chengfo-v05-completion-candidate.zip
```

ZIP 为未压缩的说明性清单：候选静态文件 + `data/manifest.json` + 选定的包外结果（见 `data/manifest.json` 与归档报告）。预期 ZIP hash 不嵌入自身，以免循环。记录独立得到的字节数、成员数、CRC、SHA-256。

## 2. 全新解压运行

```bash
T="$(mktemp -d /tmp/chengfo-v05-final-review.XXXXXX)"
unzip -q /Users/ray/Documents/chengfo-v05-completion-candidate.zip -d "$T"
cd "$T"
python3 chengfo.py --workspace /Users/ray/Documents test
python3 chengfo.py --workspace /Users/ray/Documents baseline
python3 chengfo.py --workspace /Users/ray/Documents validate
python3 chengfo.py --workspace /Users/ray/Documents truth
python3 chengfo.py --workspace /Users/ray/Documents acceptance
python3 chengfo.py --workspace /Users/ray/Documents all
```

`all` 会先写 manifest 再自测、归档到解压副本的兄弟路径、最后从另一个新临时目录做提取/validate 自测。记录子命令退出码、测试与校验报告、重建 ZIP hash、基线未变更事实、解压文件数。Python hash seed 改变不应改变归档身份；如时间允许，在第二个新的解压目录设置不同的 `PYTHONHASHSEED` 复跑 `all` 并比对。不要把临时目录、`__pycache__`、`.DS_Store` 等带回包。

## 3. 独立判定清单

- [ ] 原 22 工作包及 M4-13 ZIP/hash 保持只读；77 行基线未变；无 M4-14。
- [ ] 12 模块 5 草稿/7 blocked/0 accepted、6 草稿单元/25 作者列出目标、36 模型槽全 not_run、真实活动/评分/签署/清权全 0 与原件一致。
- [ ] 20 个来源清权记录逐项未清；无模板冒真实授权。11 项外部门槛均未收原件（除非收到的新原件被另按接收流程审验）。
- [ ] 14 验收项 0 通过、发布 blocked、V0.5 未完成；用户集中决策 6 项无一项越权执行。
- [ ] 本地构建、测试、manifest、归档与干净解压复测通过；失败/限制清晰报告。
- [ ] 任何报告未把作者映射、公开许可观察、合成演练、空表单、自动测试当真实专家/授权/模型/人工/用户/伦理证据。

独立复验通过也仅说明“技术候选在该范围可复现”。**正式冻结、公开发布和收费由用户决定**；真实外部门槛未闭环时不得以技术通过宣称项目最终验收。
