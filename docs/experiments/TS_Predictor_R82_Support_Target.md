# R82 · 实际残差支撑、双参考合并以及 skip 的配对价格

R81 的两状态模型在多数窗口降低 skip 的原生分数价，较简单的面积增减却在多数复核窗省得更多。将所有显式 skip 对应的 CU 保留到同一 CTU 解析完毕，再读其最终量化网格。这样能直接检验两级关系：历史是否预测了当前真实支撑，当前支撑和已选择的 skip 有何联系。这个未来读数仅在诊断器使用。

对于两个等权可靠度的面积比例，平方损失之和在两者的中点取最小。同一 CU 有 n 个共有格点，两图的平滑率分别为 (k₁+1)/(n+2) 和 (k₂+1)/(n+2)。中点相对最新率的偏移符号恰为 k₂−k₁ 的符号。包含 k 个真实非零格点时，共同分母 d 下，将预测 p 换成 q 的总 Brier 损失减少量为 (q−p)(2kd−n(p+q))/d²。Lean 证明了中点、损失差及固定当前价格行、边际频数交叉后的费用恒等式。[形式化规格及证明](../../lean/TSPred/SupportTarget.lean)

26 个复核窗包含 378,851 个有两幅正式参考的真实 CTU 内决策。双图中点在 23 窗的实际逐格 Brier 改进优于 R81 转移外推。全部 469,699 个 skip 事件里，已选 skip 带非零残差的次数为零；另有 15,488 个未选 skip 的区域同样没有残差。当前支撑和 skip 的关联强，但用任一项代替另一项会错误计价。[按实际当前图完成的测量](results/r82_target/heldout/targets.csv)

在既定四个开发窗上一次冻结模型。有两个完整、同层、同尺寸且属于活动 RPL 的前序参考图并且 k₁≠k₂ 时，对 R69 已选定的 CABAC 行加有限赔率修正。k₁<k₂ 选择 −30，k₁>k₂ 选择 +7。其余用 R69 行。量化与底层专家费用的更新沿用已有真实 bit。26 个复核窗的归一化分数费用均值为 −0.017164%，其中 24 窗下降。RaceHorsesC QP27 与 QP37 分别多 35.12 和 16.07 等效位。在相同作用域内，共同校准为 −0.010361%，仅根据最新图是否超过半面积校准为 −0.013126%。新取得的 PartyScene QP32 及从第 0 帧连续编码的 BQMall QP37/32/27 分别少 105.57、153.94、280.66、180.45 分数位，长度依次为 32、160、96、32 帧。[冻结整数目标](results/r82_target/model/frozen.json) · [复核价格](results/r82_target/heldout_fit/points.csv) · [新增区间](results/r82_target/prospective_fit/points.csv)

在 R69 同一价格行中保留真实特征和 bit 的配对，相对交叉边际平均省 0.012134%。再固定最近面积带、CU 面积、实际 slice QP、TId 与 GOP 相位，该差为 −0.000086%，且同时见过两种特征的样本只占约 1.0%。细分后可辨识的组内关系很少。单参考的校准和覆盖选择须独立对照。两张网格的独立贡献不能直接按整项的 −0.017164% 登记。[逐层条件配对与可辨识样本](results/r82_target/heldout_fit/association.csv)

正规版本使用 JVET_BJUT_TS_R82、TS_R82_MODE=7 和 SPS 版本 82。编码器、解码器共用同一格点计数与整数表。只有完成一张图后才从已有三分量幅度字节打包支撑位图。使用不同 SPS 的旧参考若只有有效幅度字节，仍可恢复同一面积计数。每图存一张联合非零位图，每个适用 CU 两次矩形计数。实际速度和算术文件的增量需要关闭诊断的独立程序核验。当前正式 C/E 全帧方案继续使用已经冻结的 R69。

## 正常双端、曲线与复杂度

源码 01d9c030 的 R82 读端接受了 34 条完整研究码流，逐图核验 1,344 张重建。正常写端在 BQSquare 起点 96、QP27 的 32 张图上逐字节复现独立整数算术编码器，相对 Current 少 536 位、相对 R69 少 64 位。该写端从进程检查点恢复过，编码时间单独标记。26 个复核窗中，R82 相对 R69 的实发变化均值为 −0.01579%，22 窗减少、1 窗持平、3 窗增加。实际增加的是 BasketballDrill QP27 的 16 位、RaceHorsesC QP27 的 64 位和 QP37 的 16 位。[逐文件和分数价](results/r82_target/transport/wire.csv) · [正常解码](results/r82_target/normal_receiver/identity.json) · [正常编码回执](results/r82_target/normal_encoder/BQSquare_s96_q27.json)

四个有完整 QP 的 32 帧窗口，先分别按 Y/U/V 积分并计算 (6Y+U+V)/8，R82 对 Current 的四序列等权均值为 −0.15175%。BQMall、BasketballDrill、FourPeople、KristenAndSara 分别为 −0.11483%、−0.18343%、−0.18176%、−0.12700%。按各自全长重权启动段及稳态 GOP 的条件场景为 −0.23843%。已对包括两个基准在内的 72 条分量积分以 Lean 有理数复算，单独重新加载正常码流、逐图位数和十六进制 PSNR 也复现全部曲线。七序列全帧验收仍待测。[逐分量曲线](results/r82_target/four_curves/curves.csv) · [结点和预测口径](results/r82_target/four_curves/identity.json)

固定单核、剔除热身、穷举三程序的六种顺序，R82 普通 DecoderApp 的 CPU 时间相对官方 Current，在 BQMall QP32 为 101.46%，FourPeople QP27 为 99.64%，RaceHorsesC QP37 为 101.63%，PartyScene QP32 为 100.34%。每组内的三个程序均在同一内核启动期完成且各自逐图核对。两窗超过通常的复杂度门槛。下一轮以最新支撑面积直接估计双参考概率的边际分布，配对检验第二张网格的独立贡献。[计时与波动范围](results/r82_target/decode_timing/ratios.csv)

## 只用源码宏启用 R82

在支持源码默认模式的版本中，将 `source/Lib/CommonLib/TypeDef.h` 里的 `JVET_BJUT_TS_R82` 设为 `1`。按该文件的默认定义，R48、R56、R66、R69 会一起编入。编码器在没有显式模式设置时选择 SPS 版本 82、工具掩码 7。解码器读取 SPS。将同一宏设为 `0` 并重新编译，普通启动采用 Current，此时显式请求开启 R82 会报错。本地分支 `codex/r82-macro-on` 已将这一行设为 `1`。

在源码根目录运行以下两条命令。

```bash
cmake -S . -B build
cmake --build build
```

Linux 单配置构建默认生成 Release，两个程序位于 `bin/release/`。编码仍沿用原有输入、QP 和 LBeu 配置。普通编解码的生效行分别是 `TS R82 encoder compiled=1 enabled=1 mask=7` 和 `TS R82 decoder compiled=1 enabled=1 mask=7`。显式的环境设置优先。单独设 `TS_R82_MODE=0` 关闭 R82，单独设 `TS_R69_MODE=7` 选择 R69。本机基础 CMake 的 Release 启用了 LTO，历史封存版显式关闭了 LTO，比较耗时需统一构建选项。

宏开启与关闭两版均用空的 `CMAKE_CXX_FLAGS` 完成编译。4 帧开关回归中，默认开启的整条码流逐字节复现原封存 R82，默认关闭的整条码流逐字节复现官方重训练 Current，显式 R69 对照也复现了已封存版本。实际 SPS 读回了 82/7 和门控对照 82/4。新解码器独立解码原 32 帧 R82 码流，所有重建哈希相同。[构建身份与验证回执](results/r82_target/macro_build/verified.json)

## 给脚本窗口的交接单

1. 本轮名 ts_r82，正式对照包括官方重训练 Current、R69 mode 7 和 R82 mode 7。两种研究码流各自由 SPS 选择语义。
2. 冻结开发四窗，复核先用已有 26 窗，再把新 QP 与连续 160/96/32 帧单列，重叠前缀不重复加权。
3. 核对真实量化位图、最终 CU 支撑、CABAC 入口行、实发字节和两端全部 MD5，并核验 Lean 的整数目标。
4. 三项统计对照为共同修正、最新支撑占比、双参考中点方向。后续独立测量完全不读取第二幅图的校准器。
5. 源脚本为 ts_r82_target.py 和 ts_r82_fit.py。保留压缩充分统计，不保存逐 CU 的原始像素。
6. 正规程序不增加 RDOQ。编码和解码分别以正常、无检查点的同核对照测时间。
7. 分量 BD 以四个 QP 的完整曲线求值，再按 6:1:1 加权。分数价和中间前缀单列。
