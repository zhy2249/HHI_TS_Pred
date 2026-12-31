from results102 import *
def deliver():
    bench=rows(fin/'time.csv')
    def ratio(b,t):return float(next(x['ratio']for x in bench if x['benchmark']==b and x['group']=='overall' and x['version']==t))
    main=ratio('matched','W1');extra=ratio('specialized','W1');speed=ratio('specialized','W2')
    reg=rows(top/'registry.csv');mem=rows(top/'rom/summary.csv')
    def method(t):return next(x for x in reg if x['version']==t)
    note='W2 的等价实现降低了本次配对总时间，仍需看不同机器及程序布局的一致性。'if speed<extra else 'W2 未能降低本次配对总时间，其额外代码分离不作为提速推荐。'
    if max(main,extra)<=103:
        verdict='W1 在两组完整矩阵都满足 103%，但最差工作点与逐片剔除结果不支持普遍保证。'
    else:verdict='W1 的完整矩阵测量有一组超过 103%，不能宣称稳定同时达标。'
    text=f"""# 交付、结论与后续试验

## 阶段判断

**建议优先保留 W1 作为标准化讨论与正式验证的主参考。** 同一版本在 32 帧 C/E 主窗口为 −1.20677%，同核 28 点正反序总 CPU 为 {main:.3f}%，逻辑定长模型 16,380 B，每子流额外持久状态 432 B。独立重跑的四程序矩阵中 W1 为 {extra:.3f}%，W2 为 {speed:.3f}%。{verdict}{note}

两个额外三帧原生窗口的 W1 均值为 −0.90321%，无法用它确认长期 −1.20%。目前没有得到同一版本在所有内容、所有口径上都达标的证据，也没有正式全帧、芯片吞吐或跨平台一致性结论。V2 的 −1.43251% 是本轮高容量对照的主窗结果。没有将它与其他版本的时间和内存合并。联合追求 −1.35% 乃至 −1.50%、102% 及更小 ROM 仍待突破。

## 十一个研究问题的回答

1. **有效信息。** 直接压成单一时间尺度会明显损失；完整路径下，显式历史真值仍有增量。去掉它以后 U1 仍能超过 1.20% 主窗收益。现有对照证明了这些约束下的价值，不能证明任何单个输入对所有模型都必不可少。
2. **简化。** 有限时钟、四位格点和单次行变换降低了参数与状态。W1 进一步只取共享库前缀。压缩模型大小和减少软件指令并不总是同步。
3. **统一方式。** 用原上下文与族级共享观察共同形成地址。统一的带符号证据和两个误差矩决定一次最终划分。上下文细分与多时间尺度不再分别生成多级修正。
4. **基础概率。** U1 地址能独立于当前行生成；K1 在限定更新上能由名义状态与边界位恢复有效状态。直接去除快慢状态仍不合算。主版本保留原估计器，尚未彻底消除这种双重结构。
5. **相邻依赖。** 地址之间、速度和曲率积之间不互相串接。校准器的发布不依赖发布位真值。U1、U2 取消辅助结果索引。原算术区间、合法分支、空间元数据和相同上下文的更新仍是关键约束。W1 还需要部分上一事件标签。
6. **独立压缩。** 所有主候选无新增时域读取。以七片等权 32 帧重放及逐样本核对为证，W1、U1、V3、V2 均进入目标区间。新位置与 B 类的实际幅度更低，正式平均未知。
7. **解码时间。** 同轮主组 W1 达到 103% 以内，U2 更轻但码率收益下降，四点压力组没有重复七片均值。以第五章完整复测和波动为准。
8. **存储。** W1 定长压到 16 KiB 内，U1 同一容量下只用 256 B 子流状态，U2 同时低于 8 KiB 和达到 256 B。指令、临时值、SPS、行缓存和复制成本分列。
9. **对 E10.1 的进步。** W1 的固定布局和状态明显收缩，速度更好，压缩效率弱于 E2。V2 在主窗优于 E2 的代价是更多计算与存储。U1 在去除显式历史标签和当前行地址依赖方面最清晰。
10. **提案价值。** 可继续作为熵编码提案原型。实验扩展位与标识没有标准分配，不能与未修改解码器互通。需补充分区与重启规范、可用邻域的形式化语义、模型固化方式、位深与非法码流测试、时序综合和复杂度对照。
11. **下一步。** 优先对 U1 的提前寻址做硬件调度，结合 W1 的单字典预算，限制最坏 32 包和边界遍历；其次研究符合更新一致性的按置信度停止条件。RDO 可用当前行与发生概率估计条件分支，试探编码必须保存并回滚校准器、历史、几何与频域摘要，最终用独立曲线分解决策反馈。本轮未改变编码决策，也未用参考帧或无关滤波器补偿损失。

## 源码与身份

每个发布版用独立完整包 `E102-版本-HHI.zip`。对应 `-source.zip` 只含 `source/`，适合替换完全相同的工程副本；顶层 Makefile 与默认并发控制随完整包提供。不要把多个版本的头文件和常量表混装。模型 ID 是解码兼容标识，版本名识别实现。下表给出完整包中 `E102-SHA256SUMS` 的 SHA-256 前 16 个字符。
 
"""+tab(['实现','标识','模型与路径','源码清单前缀'],[(t,method(t)['identity'],method(t)['phase']+'/'+method(t)['model'],method(t)['root_sha'][:16])for t in ship]+[('W2','0x5d01','W1 等价实现',json.loads((fin/'W2_identity.json').read_text())['pack'][:16])])
    text+=r'''
在隔离分支 `codex/atg-e102` 中保留 W1。Git 自动同步只含文档和派生表，本地 ZIP 是源码交付依据。标识 `0x5d01` 的 W2 仅改变执行组织，代码和模型核验见 `Final/W2_identity.json`、`W2_resource.csv`、`W2_decoded.csv`、`W2_emission.json`。

### 构建与回退

在包含发布压缩包的目录，使用空的解压目标。与本机相同的 Linux、GNU C++17 和 CMake 环境下执行

```bash
unzip E102-W1-HHI.zip
cd HHI
sha256sum -c --status E102-SHA256SUMS
make -j
```

默认 Makefile 限制子构建并发为 5，可用 `HHI_JOBS` 指定。交付核验含 `EncoderApp`、`DecoderApp` 和 `DecoderAnalyserApp`，可执行文件在 `bin/release/`。工程命令行和每序列路径沿用原项目。示例只运行一个既有三帧点，将输入变量指向对应的 832×480、30 Hz、8 位 4∶2∶0 原片。

```bash
unset HHI_ATG_E81 HHI_ATG_E82 HHI_ATG_E83 HHI_ATG_E84
unset HHI_ATG_E85 HHI_ATG_E9 HHI_ATG_E10 HHI_ATG_E101
unset HHI_ATG_E102
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg \
  -c cfg/per-sequence/RaceHorsesC.cfg -i "$RACE_INPUT" \
  -fs 224 -f 3 -q 37 --TemporalSubsampleRatio=1 \
  --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  -b check.bin -o enc.yuv
bin/release/DecoderApp -b check.bin -o dec.yuv
cmp enc.yuv dec.yuv
```

- `source/Lib/CommonLib/TypeDef.h` 中保留 `CABAC_RETRAINED_INIT`，`JVET_BJUT_ATG_E102=1` 时默认启用。确认编码器日志包含 `compiled=1 revision=W1 profile=1`，解码器为 `revision=W1 profile=1`。其他候选替换版本名即可。设置任一旧路径环境变量，即使值为零，也会触发冲突检查。
- 运行时在上述编码命令前加 `HHI_ATG_E102=0` 回到原语法。解码器按照码流 SPS 识别状态。完全编译关闭时，在单独副本将同一个宏改为 0，重新构建。该模式默认关闭，显式启用会报错。非法值、旧版变量冲突、无支持能力和错配身份均有拒绝检查。原重训练 Current 仍应独立保留作为正式测时分母。
- 宏关闭版与原始版全程序哈希无需相同。以原语法、逐样本重建及相同输入的发码字节为回退判据。合成两帧验证字节一致，实际片段另验解码，不外推到未测配置。

### 研究资料包复核

从交付目录解压 `E102-Research.zip`。仅复算表格和整数性质无需原始视频。下列命令从研究包的 `E102` 目录运行。

```bash
sha256sum -c --status SHA256SUMS
python3 -B verify.py
python3 -B lab/range102.py results/Final/maths_ranges.json
PYTHONPATH=calculator python3 -B -m unittest \
  test_ts_results_ledger.QPResultsTests
g++ -std=c++17 -O2 lab/math102.cpp -o checkmath
./checkmath
lean lean/Proof.lean
```

独立工程已构建时，可执行 `python3 -B smoke.py ../HHI W1` 重建合成两帧并比对冻结指纹。推荐 Lean 4.36.0。`verify.py` 复算曲线与时间并校验归档指纹，不能代替对真实码流重新解码。`models` 中记录16 个已完成主组原生解码核验版本的静态预算字典与两种布局。`lab` 中的训练、历史重放与任务调度脚本是本机工作记录，依赖既有版本的观测器、原模型与相应素材，不属于离线复算入口。未分发原片、历史训练事件或系统检查点。实际重新训练需要相同历史资源与软件环境，使用已固化模型的编解码工程无此依赖。

## 正式验证建议与脚本交接

建议先冻结 Current 与 W1 的 C/E 对照，再按用户决定加入 U1、V3 或 V2。若需要更轻量对照再补 U2。B 类另表，不混入 C/E 主口径。提交前先验证程序启动身份、输入起点、解码重建、配置与逐点文件完整性。以下是待审批方案，当前没有提交队列。

1. 轮次与源码　`test_ATG_E102`，分支 `codex/atg-e102`，使用本地 `E102-W1-HHI.zip`，清单前缀 `f0d1648bc4c2170c`，方法表见本章。
2. 方法与顺序　原始 Current、W1。候选宏 `JVET_BJUT_ATG_E102=1`，预期 `revision=W1 profile=1`，SPS `0x5d01`。
3. 对照与通道　独立重训练 Current `e25ebd60e3df`，见 `Trails/identity.json`。同轮同机，同等公共优化，不新增通道限制。
4. 测试矩阵　LB_HIGH、NumSignPred=4、步长 1、C/E 七片、QP22/27/32/37。正式帧数待确认，按各片原始配置建议每方法 28 点、两版 56 点。B 类不在本组。
5. 程序与产物　`make -j`，核验三个应用、SPS、重建、码流、日志、耗时、源清单和配置。默认不开统计。
6. 写表与回传　按脚本规范自动汇总并回传 reports、逐点哈希和时间。逐片分量积分、6∶1∶1 合成、C 与 E 分列、七片等权。
7. 本轮验收　只保留交接与预检要求。未授权正式全帧或服务器队列。回复最小复制清单、无参数入口、汇总命令、输出位置及实测范围。
'''
    write(d/'06_delivery.md','\n'.join(x.rstrip()for x in text.splitlines())+'\n')
    mainnote=f"""# E10.2　统一概率引擎与 CABAC 结构研究

主交付 W1 使用同组权值的不同计算前缀。LB_HIGH、固定决策，32 帧 C/E 七片等权 −1.20677%，28 点正反序解码为 Current 的 {main:.3f}%，另组复测 {extra:.3f}%。新位置两片各三帧原生均值 −0.90321%。{verdict}未开展正式全帧实验。

1. [概率映射、时钟与状态恢复](01_theory.md)
2. [联合表示、计算预算、证明及相关工作](02_construction.md)
3. [收益、消融与独立验证](03_results.md)
4. [源码结构、存储与硬件代价](04_hardware.md)
5. [解码时间与波动](05_timing.md)
6. [交付、复现与脚本交接](06_delivery.md)

[逐点记录与分量曲线](../results/atg_e102_20261218/README.md)。源码使用本地完整包，自动同步不含源码。
"""
    write(d/'README.md',mainnote)
if __name__=='__main__':deliver()
