# E8.5 逐点结果与来源

[研究说明](../../atg_e85/README.md) · [程序、源码、输入清单摘要](catalog.json) · [CP1 冻结记录](frozen.json) · [构建选项与程序身份](build_identity.csv)

## 1　四点数据

均为 LB_HIGH，QP 22、27、32、37，步长 1。下表的帧号为源起点。主方案为 CP1 的 E85-B 和 E85-H。E8.3-F 与 E8.4 F2 读取同一份文件，所有码率表的 E8.3-F 列同时适用于 F2。Current、E4.1、E8.2、E8.3-F 为四个直接参考。单点实际位数、文件总位数、kbps、三分量 PSNR、对应 Current、摘要和来源在 points 表内。PSNR 使用实测十六进制值解析的浮点数。

|范围|内容|逐点|分片名|均值|单点替换|
|---|---|---|---|---|---|
|main|RaceHorsesC 224、FourPeople 512 各三帧，原生六方法|[48 点](main_points.csv)|[曲线](main_curves.csv)|[等权](main_means.csv)|[QP](main_qp.csv)|
|hold|RaceHorsesC 160、FourPeople 448 各三帧，保留位置|[48 点](hold_points.csv)|[曲线](hold_curves.csv)|[等权](hold_means.csv)|[QP](hold_qp.csv)|
|history|RaceHorsesC 32、FourPeople 96 各 32 帧|[48 点](history_points.csv)|[曲线](history_curves.csv)|[等权](history_means.csv)|[QP](history_qp.csv)|
|transfer|BasketballDrill 384、Johnny 352 各 32 帧|[48 点](transfer_points.csv)|[曲线](transfer_curves.csv)|[等权](transfer_means.csv)|[QP](transfer_qp.csv)|
|supplement|上述四组增加 S，另含 extra 七方法|[60 点](supplement_points.csv)|[曲线](supplement_curves.csv)|[分组](supplement_means.csv)|[QP](supplement_qp.csv)|

- 主表 `source` 字段区分原生回执、存档 Current 与固定路径重写。补充表以 `status` 记录来源类型，`source` 记录归档相对路径。原生身份详见 [native](native.csv) 和 [S 单点](supplement_native.csv)。原生表与四点表有重叠。S 的完整曲线按固定路径登记。S 的选择发生于 CP1 复核之后。
- [transfer 的来源](transfer_inputs.csv)与 [extra 的来源](extra_inputs.csv)分别核验。extra 为 RaceHorsesC 128 开始的 32 帧，QP22 与其余三点出自不同批次的 Current。它只作单片名额外检查。各组独立积分，不跨来源合并均值。
- [other](other.csv) 为 BasketballPass 96 两帧 LB_HIGH 与 BQMall 400 三帧 RA_HIGH，均为 QP37，不计算 BD-rate。S 为重写，其余六种方法均有原生回执。
- 负号代表节省，百分数按 6:1:1 加权三分量 BD-rate。单点替换只将 `replaced` 指定的 QP 替换为候选，其余三点为该列参考。各 QP 不能相加。复核调用项目 `ts_results_ledger.py`，不改写历史全帧数据库，无补点。

## 2　解码与计时

|程序和输入|轮次|汇总|按片名及 QP|每点波动|每次 CPU 秒|
|---|---:|---|---|---|---|
|CP1 三帧主测八点|8|[汇总](time/main/summary.csv)|[分组](time/main/groups.csv)|[逐点](time/main/points.csv)|[512 条](time/main/time.csv)|
|CP1 三帧保留八点|4|[汇总](time/hold/summary.csv)|[分组](time/hold/groups.csv)|[逐点](time/hold/points.csv)|[128 条](time/hold/time.csv)|
|CP1 长窗八点|5|[汇总](time/history/summary.csv)|[分组](time/history/groups.csv)|[逐点](time/history/points.csv)|[200 条](time/history/time.csv)|
|CP2 三帧主测八点|4|[汇总](supplement_time/main/summary.csv)|[分组](supplement_time/main/groups.csv)|[逐点](supplement_time/main/points.csv)|[128 条](supplement_time/main/time.csv)|
|CP2 长窗两点|4|[汇总](supplement_time/complex/summary.csv)|[分组](supplement_time/complex/groups.csv)|[逐点](supplement_time/complex/points.csv)|[32 条](supplement_time/complex/time.csv)|

同目录的 `meta.json` 登记核与程序身份，`cycles.csv` 登记轮次合计。各法时间为每点中位数之和，分母是同组原 Current。额外公共优化关闭。[编码时间](encoding_time.csv)为单独六核并发的同一三帧点。其它编码回执的并发负荷、CPU 及检查点条件不同，不纳入此对照。

[解码重建](decode.csv) · [S 解码逐帧检查](supplement_checks.csv) · [开关和分析器](controls.csv) · [CP2、分析器与旧版本拒识](profile_checks.csv) · [输入指纹](inputs.csv) · [逐事件一致性](parity.csv)。同一码流可被多个程序读取，包含重复参考，核验次数与独立输入数分开。

## 3　模型和开发记录

- [拟合](fit.txt)、[开发](stability.txt)、[三帧主测](main.txt)、[保留位置](hold.txt)、[长窗](history.txt)、[RA](ra.txt) 和 [D](smoke.txt) 登记窗口。[训练统计](learn.csv)、[分支规则](models.csv)和[逻辑状态](size.csv)登记所用模型。
- [逐组调用](events.csv)、[汇总](event_summary.csv)、[组内价格](cost_families.csv)、[价格到码流](transfer.csv)、[单项干预](interventions.csv)、[消融](ablation.csv)、[CP2 诊断](sparse_diagnosis.csv)、[内核采样](micro.csv)与[内核汇总](kernel.csv)为派生数据。transfer.csv 记录价格分解，与标为 transfer 的跨位置码率表分开。
- [开发筛查](stages/screen.csv)及 [A](stages/A-means.csv)、[B](stages/B-means.csv)、[C](stages/C-means.csv) 各自保存了定型前的四点结果。同目录的 pilot 与 complex 分别为四个短窗点和两个长窗点，分母仅限当轮。
- 独立工程的 `scripts/atg_e85/check.py` 从表格复算主结果与复测时间。配合本机码流输入包可复核 38 个输入点、七种方法的文件摘要、SPS 和位数。三份输入目录 streams、s-streams、rd-extra 共有 370 项文件记录，去重后为 266 个点与方法组合。rd-extra 补齐跨位置与额外组的两种已有参考文件。原始视频和训练事件不随文档发布。
