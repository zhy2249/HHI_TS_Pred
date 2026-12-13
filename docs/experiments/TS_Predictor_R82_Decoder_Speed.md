# R82 解码加速及同码流核验

原 R82 宏开启版为 6fb5831。6ccdd39 优化通用的 x86 亮度自适应环路滤波（ALF），7f8fa60 再优化 R82 支撑图、权重和符号处理。本地分支 `codex/r82-decoder-fast` 默认启用 R82 联合模式 7，码流使用 SPS 版本 82。上下级的重训练 Current 仍对应 0b22a34，时间对照采用同构建选项的源码宏关闭版 da15839c，并对网格与滤波版本分别计时。输入流取自此前封存的 34 个正常接收窗口，包含重复区间、两个 D 类窗口、两个连续 64 帧窗口和从第 0 帧开始的三个 BQMall 前缀。[构建和对照身份](results/r82_decoder_speed/build.json)

## 整程序时间

Linux x86-64、GCC 11.4、Release、LTO 开启，普通 DecoderApp。每个窗口固定一个逻辑核，先运行两个程序各一次热身并剔除，再按 AB 和 BA 交替测量。配对过程用子进程用户态和内核态 CPU 时间之和，同时留存墙钟时间。每次检查实际 SPS 生效日志和各图三分量 MD5。不同配对组独立运行，不能将各组百分数直接相加。

| 同一配对内的比较 | 窗口数 | 每窗配对 | 合计 CPU 比 |
|---|---:|---:|---:|
| 新 R82 / 旧 R82，同一 R82 码流 | 34 | 2 | 94.649% |
| 仅 ALF 优化的 R82 / 旧 R82 | 34 | 2 | 94.540% |
| 同样加速 ALF 的 Current / 旧 Current | 7 | 4 | 94.894% |
| 新 R82 / 仅 ALF 优化的 R82 | 7 | 6 | 99.406% |
| 新 R82 / 仅 ALF 优化的 R82 | 34 | 2 | 99.577% |
| 新 R82 / 同样加速 ALF 的 Current | 7 | 6 | 100.889% |
| 新 R82 / 同样加速 ALF 的 Current | 34 | 2 | 101.342% |

34 个窗口合计 1,344 帧次，每条 R82 码流以新旧两个解码器分别读回。68 个计时配对中有 66 对节省 CPU 时间。每窗两对合计均缩短，耗时降幅为 1.18% 至 12.09%。总 CPU 从 108.639 秒降至 102.825 秒，墙钟合计由 114.513 秒降至 108.497 秒。34 窗口等权的平均 CPU 耗时比为 95.074%。这是所测窗口和本机的解码时间，七序列完整帧数的复杂度仍待正式测量。[同码流逐窗](results/r82_decoder_speed/joint_all/ratios.csv) · [逐次 CPU 与墙钟](results/r82_decoder_speed/joint_all/times.csv) · [完整性](results/r82_decoder_speed/joint_all/identity.json)

配套的七窗对照固定为 BQMall QP32、RaceHorsesC QP37、FourPeople QP27、PartyScene QP32、BasketballDrill QP22、KristenAndSara QP27、Johnny QP32，各 32 帧。旧 R82 / 旧 Current 为 100.486%，只做 ALF 的 R82 / 同样优化的 Current 为 101.493%，两种输入在同一个只优化 ALF 的 R82 程序上为 101.111%。完整组合在七窗对照下低于 101%，在扩大窗口集后超过 101%。较大窗口集中的 19 窗达到或超过 101%，其中 RaceHorsesC QP27 为 104.04%。实际全帧计时必须让两端都采用相同的公共滤波实现。[原版开销](results/r82_decoder_speed/old_overhead/ratios.csv) · [仅优化滤波](results/r82_decoder_speed/tool_overhead/ratios.csv) · [同程序不同 SPS](results/r82_decoder_speed/sps/ratios.csv) · [七窗配对](results/r82_decoder_speed/joint_overhead/ratios.csv) · [34 窗配对](results/r82_decoder_speed/joint_overhead_all/ratios.csv)

七窗的额外开销测量来自同核配对。对 34 窗分别核验同流加速、工具额外开销与专用路径三组结果，并回读含热身在内的所有计时组原始日志。测试期间按任务采样 CPU、可用内存及驻留内存高水位。监测到的最低可用内存为 20,397 MiB，未启用检查点。各配对组可能与其它核的编译或编解码同时运行，微小差异存在测量波动。[全部对照](results/r82_decoder_speed/comparisons.csv) · [逐序列汇总](results/r82_decoder_speed/sequences.csv) · [资源记录](results/r82_decoder_speed/resources.json)

## 原因及正确性

10 个窗口上对原版独立采样，扩展亮度滤波函数占 524/5054 个 CPU 采样点，CU skip 函数占 11/5054。仅调节支撑打包、模型权重和符号扫描时，四窗整程序比为 99.981%，不足以支持稳定的速度判断。ALF 的重复开销来自相同类别和转置方向下反复装载、置换系数及裁剪阈值。新实现按 25 类乘 4 个方向懒加载，单次滤波调用内每个键只计算一次。每块使用约 17 KiB 的临时栈空间，下一次调用从空缓存开始。四个像素的 32 位系数对用两级 unpack 转置，18 对和 20 对两种滤波布局共享同一实现。只做滤波优化后，同一函数占 272/5068 个采样点。初始化中的四处负系数左移改为乘 4，保留原有两个低位裁剪索引。独立测试复查了所有类别、两种滤波长度与不同参数块的交替访问。[滤波实现](../../source/Lib/CommonLib/x86/AdaptiveLoopFilterEcmX86.h) · [布局证明](../../lean/TSPred/DecoderLumaLayout.lean) · [差分检查](../../scripts/ts_r82_alf_layout_check.cpp)

R82 的专用路径做了三处等价改写。第一，按 16 个幅度字节同时比较是否为零，尾部只读有效字节。第二，把七专家使用的 Q24 权重按原生 Q15 的舍入下标预计算为 3,201 行，占 12,804 字节。第三，已选的最小带序号代价必在当前符号的两个子集之一，只再扫描另一个子集。对相同滤波实现直接比较这三项，七窗中六窗节省，Johnny QP32 多用约 0.57%。[专用路径配对](results/r82_decoder_speed/joint_entropy/ratios.csv) · [权重、位图及符号证明](../../lean/TSPred/DecoderEntropy.lean) · [整数边界检查](../../scripts/ts_r82_entropy_check.cpp)

Lean 证明的是整数布局、缓存读写、概率预计算及已选符号索引的等价性质。两个新增模块均通过 leanchecker。独立 C++ 检查比对了两种 ALF 布局的 131,072 个像素通道，2,457,607 个权重输入、92,520 个支撑字及 5,000 对符号代价。另在四条 32 帧流上分别强制 SSE41、AVX、AVX2 并逐帧检查，旧版和新版的整份重建 YUV 字节数与 SHA256 一致。普通 EncoderApp 在 BQSquare 起点 96、QP27 的 32 帧复现旧 R82 全部 42,656 字节、每图实际位数及十六进制 PSNR。未新增量化搜索或逐块信令。[跨 SIMD 与 YUV 校验](results/r82_decoder_speed/joint_simd.json) · [正常编码回执](results/r82_decoder_speed/joint_encoder.json)

把专用改动从七窗扩展到 34 窗后，同一 ALF 下的 CPU 时间合计下降 0.423%，24 窗降低，10 窗增加。增加最多的三个窗口为 BasketballDrill QP37、BQSquare QP27 与 FourPeople QP32，分别多用约 0.83%、0.83% 和 0.77%。单项改动的收益只按同一组内的直接配对估计。[专用路径逐窗明细](results/r82_decoder_speed/entropy_all/ratios.csv)

## 复现

从本分支根目录执行，`--data` 指向持有原始签名和码流的研究工作树，`--before` 指向封存的原 R82 宏开启程序。运行目录和汇总目录应使用独立名称。

```bash
cmake -S . -B build
cmake --build build --target DecoderApp EncoderApp --parallel 4
taskset -c 6 python3 scripts/ts_r82_speed.py \
  --data ../HHI_TS_decoder_r20 --before ../HHI_TS_R82_macro/bin/release/DecoderApp \
  --after bin/release/DecoderApp --cycles 1 \
  --work runs/decoder_speed/replay --out runs/decoder_speed/replay_report
(cd lean && lake build TSPred && lake env leanchecker TSPred.DecoderLumaLayout && lake env leanchecker TSPred.DecoderEntropy)
```

Linux x86-64 下两个独立差分入口可用下列命令运行。滤波测试也用 `-mavx2 -DUSE_AVX2` 执行。独立头文件测试的 AddressSanitizer 与 UndefinedBehaviorSanitizer 组合使用 `-fno-sanitize=vptr`，因为测试程序不链接 ALF 多态类的实现。

```bash
for test in alf_layout entropy
do
  c++ -std=c++17 -O2 -DNDEBUG -DTARGET_SIMD_X86 -DENABLE_CABAC_DUMP=0 -DENABLE_TRACING=0 \
    -I source/Lib -I source/Lib/CommonLib -I thirdparty -I thirdparty/sadl -msse4.1 -DUSE_SSE41 \
    -ffunction-sections -fdata-sections -Wl,--gc-sections "scripts/ts_r82_${test}_check.cpp" -o "build/r82_${test}_check"
  "build/r82_${test}_check"
done
```

## 给脚本窗口的交接单

1. 目录 ts_r82_decoder_speed。原 R82 为 6fb5831，滤波对照 6ccdd39，最终 7f8fa60。
2. 开关 `JVET_BJUT_TS_R82=1`。关闭版设 0，旧、新两版均采用相同的 Release、LTO、目标 CPU 与普通 MD5 验证。
3. 比较绝对解码耗时使用原 R82 码流，比较额外复杂度时使用对应重建逐图相同的 Current 与 R82 文件，双方都编入通用 ALF 加速。
4. 使用已登记的 34 窗及七个单独配对的 C/E 窗。每组一次热身，测量顺序交叉。
5. 留存版本、二进制及流 SHA、每次 CPU、墙钟、顺序、启动期和解码哈希。
6. 用 ts_r82_speed.py 生成 identity.json、windows.csv、times.csv 与 ratios.csv。保留所有耗时退化点。
7. 仅验收速度与重建等价。正式全帧实验仍暂停，保留此前 BD 结果的原始口径。
