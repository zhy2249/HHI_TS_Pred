# ATG-E3 增量程序

先读 ATG_E3_20261214.pdf 和 docs/experiments/ATG_E3_Video_System_20261214.md。实验系统为独立的 E3V1 格式，不能用普通 HHI 解码器读取。Linux x86-64，GCC 11.4 或兼容的 C++17 编译器，Python 3.10 以上。图像复核需要 NumPy，Lean 证明只依赖 Std。所有命令在包根或 HHI_TS_pred 项目根执行。输出目录使用新路径，命令不提交任何调度作业。

## 1. 无视频核验

```bash
python3 -B scripts/atg_e3/check_tables.py
python3 -B scripts/atg_e3/build.py --out runs/e3-repro --sanitize
ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 lean scripts/atg_e3/Quotient.lean
```

第一条命令从随包小表重新建立所有参考和测试元组，调用项目台账的曲线及单点替换计算，核对逐序列、逐 QP、等权均值和冻结重建摘要。第二条重建 V1、V2、V3、匹配版和加速副本，执行小型穷举、精确除法比较及模拟视频回环。它不调用外部视频编码器。编译参数含 -march=native，跨机器二进制摘要可能不同。重建位流具有统一的整数解码规则，浮点数参与编码器的最后选择，跨编译器不保证相同的模式同分裁决。

## 2. 完整编码文件与独立解码

用上一步编译的程序，以 RaceHorses 低延迟 300 帧名义 QP32 为例。解码器只读新文件。输出为 8-bit YUV420，尺寸与源一致。实际编码器会在标准输出报告完整字节、分量误差与 CPU 时间。

```bash
d=runs/e3-repro
"$d/v3" encode fluma 416 240 30 300 32 "$HOME/videos/classD/RaceHorses_416x240_30.yuv" "$d/test.e3" "$d/enc.yuv"
"$d/v3" decode -b "$d/test.e3" "$d/dec.yuv"
cmp "$d/enc.yuv" "$d/dec.yuv"
```

同一接口可使用 apair、ameet、aluma、fpair、fmeet、fluma、freplay、ffreeze。对照关系见数据附表。不要用不同模式产生的文件互相覆盖。编码及解码过程需要保存一帧的参考/状态，编码器反向装配需要该帧的路径计划，另有完整压缩文件缓冲。

## 3. 全帧矩阵

保持 videos/classC、videos/classD 的目录结构和项目内指定的序列名。输入根可改用 --videos。下面示例执行真实编码和解码，不需要 HHI 程序。默认 --jobs 1。先跑完整主实验与指定的控制，再执行复核，独立目录可按相同参数续跑。实际研究采用同一 catalog 的各组任务，汇总读取回执时会核验二进制和输入、码流与结果表。

```bash
d=runs/e3-repro
python3 -B scripts/atg_e3/reproduce.py --runs "$d" --jobs 6 --stages discovery revision main continuous matched
python3 -B scripts/atg_e3/reproduce.py --runs "$d" --jobs 3 --stages audit tables
python3 -B scripts/atg_e3/analyze.py --runs "$d" --out "$d/tables" --check
python3 -B scripts/atg_e3/timing.py --runs "$d" --cpu 0 --repeat
```

每个正常工作点保留 full.e3、result.json 和编解码日志。临时重建在完成全序列 SHA256 后清理。matched/ 保存同一有限路径质量的连续码。summary 中 all 为完整四点，单点诊断不相加。连续长流 C 的 pair 是 V3 中保留的同名控制，D 用 V2 的 revision/pair。每个输入集合只用于已列明的版本。第一次运行需要数 GB 磁盘及较长的 CPU 时间。

## 4. HHI 子实验

此部分需在 HHI_TS_pred 的宿主基线 dab4d9a（source 未变的后续文档提交也可）执行。需要 GNU Make、带编译数据库的原始 Release DecoderApp 对象、原始 Current 码流及 E2 接口。输入位置与指纹见 E2 的 identity.csv 和 run.py。将本包 scripts/atg_e3/ 和所需 scripts/atg_entropy/ 放入工程，保留已有文件。通过 --inputs 和 --controls 指定两组原始文件的目录。

```bash
cmake -S . -B build/e3-base -G 'Unix Makefiles' -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF
cmake --build build/e3-base --target DecoderApp --parallel 6
python3 -B scripts/atg_e3/hhi_audit.py --base build/e3-base --out runs/e3-repro/bo
python3 -B scripts/atg_e3/hhi_quotient.py --base build/e3-base --out runs/e3-repro/bo_coder
```

原有 build/retrained-cabac-20261211-verified/current 可省去重建并省略 --base。脚本临时生成接口编译单元并链接，不编辑原始 C++ 源文件。结果分别为 observed.csv 和 recode.csv。专用熵文件使用 0xdd 标识，不能与 E2 接口混读。读取器按当前实验的单片适用范围实现，不作为畸形输入或安全性验证。

## 5. 文件说明

- coder.hpp、image.hpp、decision.hpp、fibre.inc、video.cpp 分别给出连续码、预测与状态、候选和合并、异长后端及完整视频接口。
- matched.cpp 和 matched.py 以冻结的 ffreeze 为输入。将固定对象转为 MX32 和 MX40，从文件独立解码，比较长精度有限模型和重建。构建时不传先验模型表。
- fast.py 只对输出目录产生特化源码。timing.py 和 audit_video.py 检查字节、像素和计时。test_solver.cpp、test_math.py、test_ratios.py、Quotient.lean 分别检查搜索、容量、精确累计概率与局部代数。
- 研究包不含源视频、原始工作簿、码流、临时轨迹、HHI 工程、平台二进制或用户私有配置。
