# Predictive Unified Law

**当前任务 · [第四轮执行说明](round4/README.md) · [主干与表征清单](round4/tasks.csv)**

主实验为 015、027、054 的跨方法大样本长训，另用 029、055 核对尺度变化。直接从第四轮说明开始，旧 ZIP 保留作协议和历史快照。

[Download the research package](https://github.com/FangSen9000/Predictive-Unified-Law/blob/main/Predictive_Unified_Law_Research_2026-12-22.zip?raw=true) · [SHA-256](handoff.sha256)

解压后请先阅读 `Unified_Law/START_HERE.txt`，按分配的任务编号开展实验，并按 `Unified_Law/RETURN.md` 交回结果。

After extraction, start with `Unified_Law/START_HERE.txt`. Run only your assigned task IDs and follow `Unified_Law/RETURN.md` when returning results.

## 交回的结果 / Returned results

A–G 七组（任务 006–058）的结果包在 [Release results-2026-12-23](https://github.com/FangSen9000/Predictive-Unified-Law/releases/tag/results-2026-12-23)，每组一个 zip，校验和见 [results-2026-12-23.sha256](results-2026-12-23.sha256)。各包的 `FINAL_REPORT.md` 写了结论、反例、剩余缺口和成本。

Result packages for groups A–G (tasks 006–058) are attached to the release above, one zip per group, with checksums in the `.sha256` file.

### 第二轮 / Round two

第二轮（006–058 里其余主干的 200 步短训、第一轮 8 个短训主干的重训、训练中的观测）按组陆续挂在 [Release results-round2](https://github.com/FangSen9000/Predictive-Unified-Law/releases/tag/results-round2)，校验和见 [results-round2.sha256](results-round2.sha256)。超过 1.9 GB 的包分卷上传：`cat <名>.zip.part-* > <名>.zip` 拼回后再校验。第一轮的结果仍在上面的 Release；被第二轮重训取代的那一版放在新包的 `superseded/` 下。

`anomaly-screen-round2-v1.zip` 是第二轮已跑完部分的跨主干异常排查（报告是包里的 `FINAL_REPORT.md`），附 057 固定老师和 020–022 的 8 类内损失两个对照。

Round two (200-step short runs of the remaining backbones in 006–058, the retrained round-one short runs, and observation metrics) is uploaded group by group to the release above, with checksums in `results-round2.sha256`. Packages over 1.9 GB are split: `cat <name>.zip.part-* > <name>.zip`, then check. Round one's packages stay in the earlier release; the round-one runs that round two replaced are under `superseded/` in the new packages.

`anomaly-screen-round2-v1.zip` is the cross-backbone anomaly screen of the finished part of round two (report: `FINAL_REPORT.md` in the package), with two controls: 057 with a fixed teacher, and 020–022's losses within their 8 classes.
