# R69 · 直接保护面积专家并与幅度、符号合用

R68 的实际留出费用显示，以当前 CU 面积和前图非零比例分别学习的七专家在 15 窗都超过 R65 的 skip 费用。额外运行一个不细分面积的七专家组，其相对单个细分组的变化为个位至十余个等效位。为降低解码上的固定工作量，去掉并行父组，直接在细分预测和 R65 之间累积一份真实费用证据。完整预测保有两个候选中最佳路径的理想一位界，细分组仍有其七专家代价。特定工况的实际定点开销和迁移需独立核对。每个空间类最多 7 个整数，零修正的相对证据恒为零。联合 CBF、块内幅度和延迟符号均置于原有算术入口，差分可单独识别 skip 的贡献。先算实发，后核验正常双端。

原生七种偏移的 512 个概率行及两种实际结果的费用差预计算。指数只在当前最高或距其 25 bit 以内的专家上形成非零定点质量，若仅一个质量非零则直接取其概率行。保留每个专家的累计费用，包括暂时输出零权重者。每个显式 skip 的所有更新在读取该 bit 之后。第一次使用和参考中断时按等权初始化，在编码端的量化试探中不更新。三位 SPS 作用面沿用 R66，版本号 69 标记新的 skip 概率。[有限专家聚合](../../lean/TSPred/OnlineOdds.lean) · [直接保护与单非零权重](../../lean/TSPred/ProtectedSkip.lean)

## 可重复构建与首次独立观察

常规 Release 构建使用独立输出目录。运行时 TS_R69_MODE=7 启用三个工具，省略或 0 使用 Current。活动 DecoderApp 直接读取 SPS，环境不提供工具版本、表或时间上下文。

```bash
cmake -S . -B build/r69-native -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_ENABLE_TRACING=FALSE '-DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R48=1 -DJVET_BJUT_TS_R56=1 -DJVET_BJUT_TS_R66=1 -DJVET_BJUT_TS_R69=1'
cmake --build build/r69-native --target EncoderApp DecoderApp -j3
```

工作模式 1 对符号启用 R48，2 对块内幅度启用 R61，4 对零残差门控启用 R65 CBF 与 R69 skip，组合取位或。三个工具共享一个版本和作用面字段。注册的 LBeu 4:2:0 使用单 slice、单 tile、关闭 WPP。历史依附于实际完整的同层参考图；只在可用的前一 POC 上取数。当前量化和模式估价保持 Current，以排除参考反馈。低延迟窗口已核对，其余编码顺序的收益和同步仍需独立验证。

四开发及 11 既有复核点的三个工具联合后，实际文件相对原版均减少，额外两个 FourPeople QP 端点也减少。BQMall 第一窗口 QP37 从 R66 的 +32 位变为 −56 位。两个分开的时段和新增的 BasketballDrill QP37 上分别为 BQMall 第二时段 −592 位、FourPeople 另一时段 −200 位、BasketballDrill −248 位。连续 64 帧 BQMall 减少 392 位。其中首次尝试 R66 时已经见过两个第二时段的该版数据，BasketballDrill QP37 则是在 R67 冻结前仅登记原始编码，之后才读取候选费用。这些均为固定重建的实际位数。正规 v1 程序封存在 runs/ts_r69/native_v1/，编码器 SHA256 为 0ca02435b7f0f3dce15ad12860f962e2e144519d68f85bc372ba0449ca4ec0a9，解码器为 d05d4eea6285cf62ac0d961c8cc47771ba6ab6733599620c58a61380ef51b4fb。[八臂实发](results/r69_joint/panel/contrast.csv) · [跨时段和连续 64 帧](results/r69_joint/prospective64/contrast.csv)

## 曲线、复杂度和完整验证入口

普通 DecoderApp 对首批 21 个窗口的 168 个输出逐一核对，其中一个窗口长 64 帧。FourPeople QP37 的第二个连续 64 帧窗口另减 408 位，新补的 KristenAndSara QP22 减 1,384 位。常规 EncoderApp 在 FourPeople 不同起点 QP37 输出与独立重编码器完全相同，正常 DecoderApp 对 32 图均与 Current 一致。32 帧四点加权 BD 分别为 BQMall −0.09418%、FourPeople −0.16305%；GOP 频率重权投影约 −0.13541%、−0.27206%。六次均衡排列解码对官方在 BQMall、FourPeople、RaceHorsesC、Johnny 各为 103.11%、98.82%、101.09%、99.15%，不同测量有离散性。[正常接收](results/r69_joint/decoded_first/checked.csv) · [C 曲线](results/r69_joint/bqmall_curve/integral.csv) · [E 曲线](results/r69_joint/fourpeople_curve/integral.csv) · [解码计时](results/r69_joint/timing_decoder_v1/points.csv)

规范的正式方案目录为 test_ts_r69_LB_CE_full，下分 retrained_current 与 r69_joint7。原始指令与文件 SHA 已由 scripts/ts_r69_full.py plan 固定在本地 runs/ts_r69_full_validation/plan.json。七序列从配置第 0 帧开始，BasketballDrill / PartyScene 各 500、BQMall / FourPeople / Johnny / KristenAndSara 各 600、RaceHorsesC 300，QP 为 22、27、32、37。两臂相同的 LBeu CFG、时域采样、十六进制 PSNR 和 MD5 SEI。真实报告需源端与接收端逐图校验、按分量积分并七序列等权平均。作业使用独立目录、编码与解码阶段均可从完成回执恢复。生成计划和用真实窗口演练报表不计为全帧结果。[正式清单预检](results/r69_joint/full_inventory_preflight/status.json) · [报表核对](results/r69_joint/full_report_check/checked.json)

## 进入首个正式操作点的依据

在同一 R69 门控下，BasketballDrill 补齐四个 QP，32 帧加权为 −0.17394%，频率重权为 −0.21102%。与 BQMall 和 FourPeople 三条完整短窗曲线等权平均分别为 −0.14372% 与 −0.20617%；这三个序列不是正式七序列结果。完整 C/E 各有真实点，新验证的 QP 与时段均有减码。两个正常编码单核点 FourPeople QP37 和 BasketballDrill QP37 的配对 CPU 分别为官方的 101.74%、99.62%，两个实际 CPU 之和相对官方为 100.61%。部分序列和单次测量超过 101%，复杂度资格仍需正式分项测量。综合 QP 曲线、独立输入、64 帧误差及时间，在一个物理核顺序启动 BQMall QP37 的 600 帧 Current 与 R69 正常程序。这是高 QP 收益相对较弱的检验点。两者完成后本地入口才登记一个全帧配对。当前无七序列完整 BD。新工程布局的测时不覆盖此冻结程序。[第三条曲线](results/r69_joint/drill_curve/integral.csv) · [E 类编码配对](results/r69_joint/encoding_fourpeople_AR/summary.csv) · [C 类编码配对](results/r69_joint/encoding_drill_RA/summary.csv)

本地正式运行以算法源码 ce7ae78、测评脚本 ea60e53 及其后兼容的报表修订为依据。

```bash
python3 scripts/ts_r69_full.py plan
taskset -c 0 python3 scripts/ts_r69_full.py point --name BQMall --qp 37 --role reference
taskset -c 0 python3 scripts/ts_r69_full.py point --name BQMall --qp 37 --role candidate
python3 scripts/ts_r69_full.py report --out docs/experiments/results/r69_joint/full_bqmall_q37_pair
```

可携包的 SHA256 为 08044de67060caac6891784fb9768adf6f511e75189e090703521f60ef22e25a，大小 100,674,640 字节。解包后的 README 说明如何提供 YUV、固定两个程序身份、单点运行和汇总。原始视频由测试机提供。[归档和独立核验](results/r69_joint/portable_handoff/identity.json)

## 给脚本窗口的交接单

1. ts_r69，重训练 Current 和已冻结的 R48、R61、R65 表。编码参数 TS_R69_MODE 取 0 到 7。
2. 三种解码工具共八臂、同一时间窗直接对比 R66 和 R68 的门控贡献。
3. 真实发出概率与 Lean 以及正常独立解码器核对，每个分量逐帧 MD5 一致。
4. 四开发、十一历史窗口、冻结后新内容/QP、两个独立时段和连续 64 帧参考。
5. 保存单臂和组合整流、每图分项与可恢复的运行回执。
6. 分别比较正规 EncoderApp、DecoderApp 的 CPU 和波动，使用无诊断构建。
7. 在全帧门槛、跨时段校验和复杂度达到可信条件后进入大范围实际编码验证。
