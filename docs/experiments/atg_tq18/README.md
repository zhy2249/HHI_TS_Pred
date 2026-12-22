# TQ18　B0 与 D0 的原生四点验证

**AI_HIGH 四帧阶段两片等权 6∶1∶1 BD-rate，B0 相对重训练 Current 为 −0.1640%，D0 为 −0.1144%。** 在这两片上尚未同时实现节码 0.20%、编码与解码各自不超过 102%。先保留 Current。LB_HIGH 32 帧及 RA_HIGH 33 帧已启动，完整计时随后登记。

| 对照 | RaceHorsesC | FourPeople | 两片等权 |
|---|---:|---:|---:|
| B0 对 Current | −0.3055% | −0.0226% | −0.1640% |
| D0 对 Current | −0.1407% | −0.0881% | −0.1144% |
| D0 对 B0 | +0.1663% | −0.0655% | +0.0504% |

- [读出与变换基](01_model.md) · [搜索、复价与资源](02_search.md) · [测试口径](03_protocol.md)
- [逐点与台账](../results/atg_tq18/README.md) · [AI 归因](04_AI.md)

## 脚本需求交接单

1. TQ18，文档分支 `codex/atg-tq7`，前序 `f108962`。试验工程单独交付，不随文档推送。
2. `TypeDef.h` 中 `CABAC_RETRAINED_INIT=1`。`JVET_BJUT_TQ18=0/1/2` 对应回退/B0/D0。SPS 标识见 [01](01_model.md)。
3. 原始 Current 源码树 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`，本地原生新编码。B0 另作 D0 增量对照，宏 0 只核验回退。
4. RaceHorsesC、FourPeople，AI_HIGH 4 帧、LB_HIGH 32 帧、RA_HIGH 33 帧，各 QP 22、27、32、37。每版 24 点，共 72。起点见 [03](03_protocol.md)。
5. 工程解压后 `bash lab/rebuild.sh`、`bash lab/codecheck.sh`、`bash lab/smoketest.sh`。需对应的 EncoderApp、DecoderApp，检查启动名、版本、命中数和读出校验值。输入文件由本地视频目录提供。
6. 授权的短测入口 `bash lab/short.sh`，输出在 `run/` 及 `tables/`。分析 `python3 lab/analysis.py strict`。交回逐点、重建摘要、耗时与各配置四点表，按重叠质量区间独立复算，不补点。
7. 本轮只核验上述短窗，已完成点不重复。无正式全帧、服务器或 DQ8 续跑。
