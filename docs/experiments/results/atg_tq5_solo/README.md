# TQ5 独立 F3 和 F5 结果

[说明与交接](../../atg_tq5_solo/README.md) · [实验登记](catalog.csv) · [基准和输入](anchor.csv) · [各点码率与 PSNR](signals.csv)

LB_HIGH、NumSignPred 4、步长 1。8 位输入，10 位重建。RaceHorsesC 的 160、FourPeople 的 448 各起 3 帧，四点 QP22、27、32、37。共 8 个重训练 Current 锚点和 16 个独立候选点。每片每分量先做 PCHIP，按 (6Y+U+V)/8 加权，两片等权。计费按工程排除前后缀 SEI。候选 SPS 相对 Current 各增加 24 bit，已经计入。无补点，无用时评测。

| 方案 | 对照 | RaceHorsesC | FourPeople | Y | U | V | 6:1:1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F3 | Current | -0.33632% | -0.21176% | -0.32868% | +0.11286% | -0.33313% | -0.27404% |
| F5 | Current | -0.34171% | -0.20256% | -0.30125% | +0.12071% | -0.49032% | -0.27214% |
| F3 | F5 | +0.00585% | -0.00920% | -0.02756% | -0.00796% | +0.15987% | -0.00168% |

- [直接配对](solo_points.csv) · [分量与积分区间](solo_curves.csv) · [逐 QP 替换](solo_qps.csv) · [汇总](solo_results.csv)。QP 替换只换该点，其他三点采用对应参考。三组比较直接计算。
- [实际重写与独立解码](checked.csv) · [版本与回退](control.csv) · [QP37 原生抽查](native.csv)。change_header 参考原联合码流的 SPS，header_vs_current 参考 Current 的 SPS。两个候选的重建对各自联合版逐样本一致，非原始 Current 重建。16 点中有 4 项另作独立原生复编码，未作重复计数。
- [版本差异](changes.csv) · [源码包指纹](package.json)。原始锚点和原联合版来源在 [TQ5 数据页](../atg_tq5/README.md)。实测身份独立于上一版，无正式全帧结果。
