# HHI 项目研究源码与归档恢复　2026-12-31

本次保留同一仓库的 39 个工作树、分支、正式源码、已有交付件和冻结模型。清理前核对远端分支，研究相关文件按各自分支提交。非本轮研究的未提交修改、外部输入和结果工作簿留在本机。没有启动编码任务，DQ8 保持暂停。

## 空间与范围

按清理前 Linux 实际分配量计，归档 70.63 GiB，直接删除可再生成内容 1.57 GiB，共计 72.20 GiB。硬链接只计一次。WSL 内部可用空间从 725.54 GiB 增至 797.32 GiB，净增 71.78 GiB。E 盘实测占用增加 60.61 GiB，包含归档及索引，受同盘其它写入影响。以上统计截止于离线压实之前。D 盘实际变化与虚拟盘文件变化由 Windows 端在维护后独立记录。

| 处理内容 | 原路径数 | 分配 GiB |
|---|---:|---:|
| 大型研究轨迹，原路径保留链接 | 3,139 | 39.475 |
| 临时工程中的同内容常量，原路径保留链接 | 924 | 2.849 |
| 可再生成的编译缓存，直接清理 | 2,868 | 0.452 |
| 可重编译的重复程序，直接清理 | 60 | 1.122 |
| 历史分析文件 | 62 | 0.313 |
| 历史部署程序 | 90 | 1.684 |
| 旧版原生程序 | 616 | 12.417 |
| 历史目标文件 | 59 | 0.021 |
| 开发候选程序 | 13 | 0.346 |
| 历史码流及中间状态 | 219 | 0.317 |
| 历史实验数据 | 15,244 | 11.083 |
| 历史训练数据硬链接组 | 32 | 2.125 |

## 恢复

本机目录为 `E:\HHI_TS_pred_archive\ATG-20261231`，WSL 路径为 `/mnt/e/HHI_TS_pred_archive/ATG-20261231`。旧批次单独保留。本批次的 `INDEX.csv` 按原路径索引，`roots.json` 解释工作树根目录。`packages.csv` 列出 53 个包，`removed.csv` 仅列可重新生成的清理项。归档和原始数据都未上传 Git。

- 原路径为符号链接的 4,063 个文件需要 E 盘在线。请勿通过链接直接编辑归档，使用前先还原为本地副本。
- 历史程序和数据保存在 `packages`。需要再次调用相应脚本时先按路径还原其依赖。恢复不会自动启动测试或压实虚拟盘。
- 每份迁移文件均已在 E 盘读回并校验 SHA-256。十类别均抽样试还原，检验了内容、权限、时间和重复硬链接。两个已被历史清单引用的额外统计文件原位保留。只迁移临时工程中与正式基线字节相同的常量副本。

在 WSL 中从本批次目录执行。默认仅列出匹配项，先查看清单再决定还原范围。

```bash
cd /mnt/e/HHI_TS_pred_archive/ATG-20261231
sha256sum --quiet -c SHA256SUMS
python3 -B restore.py --match 'P/sir-d5/bvi/030/'
python3 -B restore.py --match 'P/sir-d5/bvi/030/' --verify
python3 -B restore.py --match 'P/sir-d5/bvi/030/' --out "$HOME/HHI-restore"
```

如需恢复到原位置，将 `--out "$HOME/HHI-restore"` 换成 `--original`。它只填补缺失路径或把本批次的链接替换成本地副本。已有不同内容会报错。改用 Git 中的恢复工具时，可从仓库根目录运行 `python3 -B scripts/restore_hhi_archive_20261231.py --match 'P/sir-d5/bvi/030/'`。目录迁移后用 `--archive` 指定实际路径，优先使用 `--out` 还原。恢复旧批次应使用各自的索引和工具。

## 安全保留

DQ8 的停止标记、六份检查点、八个完成点的重建和码流、对应应用与 DMTCP 运行依赖均保留。完成点覆盖 258 帧。检查点仅做静态检查和哈希校验，未实际启动恢复。继续运行前应保持本机原有环境，不能用新编译程序覆盖这些应用。

## Git 记录

表中提交为本次归档时的源码或既有分支提交，后续这份说明和恢复脚本另行提交。附加研究代码位于 `codex/atg-e10-mixed` 的 `scripts/atg_research/`。旧实验和阶段研究脚本保留历史状态，上传仅核对来源和内容，未执行全部历史脚本的回归测试。

| 分支 | 源码提交 | 本次提交文件数 |
|---|---|---:|
| `codex/atg-e10` | `6962ed1cbb17` | 92 |
| `codex/atg-e10-mixed` | `2317dd09e693` | 6155 |
| `codex/atg-e10-models` | `074905556a8d` | 仅同步已有提交 |
| `codex/atg-e101` | `32208942a1a7` | 105 |
| `codex/atg-e102` | `fb042da9c98a` | 125 |
| `codex/atg-e103` | `f9a75e6afc97` | 155 |
| `codex/atg-e104` | `f15ee6940dac` | 110 |
| `codex/atg-e11` | `03bd908c213e` | 167 |
| `codex/atg-e4-ce` | `f7578191959a` | 79 |
| `codex/atg-e6-a1` | `d8ccb222434d` | 20 |
| `codex/atg-e7-a1` | `6d7184bcc503` | 19 |
| `codex/atg-e8-path` | `27172730c812` | 34 |
| `codex/atg-e81-native` | `841605fe0b71` | 77 |
| `codex/atg-e82-speed` | `f7dcd72703f8` | 129 |
| `codex/atg-e83-efficiency` | `e1666f3d1bd9` | 159 |
| `codex/atg-e84-decode` | `7e0fd643c85e` | 174 |
| `codex/atg-e85-model` | `0ba820a628ff` | 250 |
| `codex/atg-e9-lab` | `07a6eb47e8b0` | 620 |
| `codex/atg-foundations-e5` | `6005261c50c1` | 18 |
| `codex/r82-decoder-fast` | `d5934c319981` | 仅同步已有提交 |
| `codex/ts-amplitude-rd` | `7ec07bc5aec2` | 仅同步已有提交 |
| `codex/ts-decoder-r20` | `da15839cfb9b` | 仅同步已有提交 |
| `codex/ts-predictor-retrained-cabac` | `b8fb037a4616` | 55 |
| `codex/ts-r85-ra-support` | `ae18689e9341` | 仅同步已有提交 |

## 本次离线维护记录

Windows 端工作目录为 `D:\WSL-Maintenance\Ubuntu-22.04-20261231`。检查 `progress.log` 与 `result.json`，以后者中的 `completed`、`verified`、`freeIncreaseBytes` 和 `diskReductionBytes` 为准。只能在维护完成后认定实际释放的 Windows 空间。此记录不触发下一轮研究。
