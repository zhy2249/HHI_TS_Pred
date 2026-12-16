# E85-ClassB-1　数据与来源

[码率](../../atg_e85/09_classb.md) · [模型与边界](../../atg_e85/10_cp3.md) · [原生核验、计时及交接](../../atg_e85/11_classb_validation.md) · [清单与配置指纹](catalog.json)

## 一　范围和编码来源

LB_HIGH，1920×1080，步长 1，NumSignPred=4。Current 为无实验标记的原路径。E8.3-F 和 E8.4 F2 共用一份码流。所有对照关闭额外公共提速。E85-B 是方法名，Class B 是类别。每个来源使用各自的 Current。未用历史点补齐曲线，没有正式全帧数据。

|内容|范围与状态|明细|
|---|---|---|
|Cactus 96、BasketballDrive 192|各三帧，QP22、27、32、37。8 个 Current 原生回执，另有 Cactus QP37 原生 H|[原生](native.csv) · [原七种方法](points.csv) · [新增 T、M](cp3_points.csv)|
|C/E 同位置复核|RaceHorsesC 224、160 和 FourPeople 512、448，各三帧。主测和另位置分开|[主测旧参考](../atg_e85_20261216/main_points.csv) · [另位置](../atg_e85_20261216/hold_points.csv) · [S](../atg_e85_20261216/supplement_points.csv)|
|BQTerrace 256|独立三帧 QP37，Current、T、M 原生，其余固定路径，未计算 BD-rate|[单点记录](bqterrace.csv)|
|Cactus 存档|LB 96 QP37 的 32 帧旧参考取前 8 帧，前三帧和新点重叠，不进入曲线均值|[补充单点](archive.csv)|

- 主组点的 `source` 为 native 时有来自 YUV 的原生回执。integer-rewrite 使用同一条真实语法路径，执行独立整数算术写出和原生解码。每点记录完整文件位数、HHI 汇总位数、码率、Y/U/V PSNR、Current 参考值以及本机运行目录内的相对位置。CP3 的 `log` 指向核验用解码记录，源质量从各自 Current 行获取。
- [旧标记解码](streams.csv)包含主组与存档。[逐事件核验](parity.csv)记录原模型和精简求值的一致性。[新标记核验](cp3_checks.csv)含 Class B 和两组 C/E。配置与程序检查见 [controls](controls.csv)。筛查未通过的历史普通 LB 流没有纳入本组。
- `classB`、`classB-short` 均表示上述两片名八点，CP3 表中 `main`、`hold` 为旧 C/E 两组。两批汇总分别直接计算，不可相加。

## 二　积分与时间

|数据|逐片名|均值|单点替换|
|---|---|---|---|
|原七种方法|[曲线](curves.csv)|[均值](means.csv)|[QP](qp.csv)|
|CP3 T、M 对各参考|[曲线](cp3_curves.csv)|[均值](cp3_means.csv)|[QP](cp3_qp.csv)|

四点结果由项目 `ts_results_ledger.py` 计算。每个参考和方法直接积分 Y、U、V，6:1:1 后再等权合并两个片名。各 `replaced` 列仅替换对应 QP，其余三点保持参考，结果不可叠加。负值表示码率节省。

- [原 H 等与旧 C/E 比较](comparison.csv) · [首帧及后两帧](phase.csv) · [按位数合计](phase_totals.csv) · [T、M 拆分](cp3_phases.csv) · [语法组整数价格](groups.csv)。
- [首轮原模型](time/summary.csv) · [逐点](time/points.csv) · [100 条原生计时](time/time.csv)。
- [第二轮 CP3](time3/summary.csv) · [逐点](time3/points.csv) · [100 条原生计时](time3/time.csv)。两轮同为 Cactus、BasketballDrive 的 QP22 和 32，每个工作点五轮轮换。各自使用同轮 Current 秒数为分母。`meta.json` 为输入与身份，`groups.csv` 为片名和 QP 汇总。
- [拟合后入选组](selected.csv)中 core=1 为 M 所用的八个语法族。[开发筛查](screening.csv)是名义价格或载荷比较，没有为筛查版本单独登记正式 RD 结果。CP3 的程序、源码与短流复核入口见本机包 `START-CP3.md`。
