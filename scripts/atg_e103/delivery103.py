from results103 import *
def deliver():
    bench=rows(fin/'time.csv')
    def timing(t,b='matched',k='ratio'):
        return float(next(x[k]for x in bench if x['version']==t and x['benchmark']==b and x['group']=='overall'))
    a=rows(top/'compare_means.csv')
    def rate(t):
        return float(next(x['bd_611_pct']for x in a if x['category']=='CE' and x['reference']=='Current'and x['method']==t))
    base=timing('D1','equivalent');fast=timing('F1','equivalent')
    registry={x['version']:x for x in rows(top/'registry.csv')}
    copies={x['name']:x for x in rows(fin/'releases.csv')}
    def identity(t):return copies[t]['release'][:16]
    first='F1 的同码流复测总比满足时间线，另组 D1 的测量仍超出目标。'if fast<=102.5 else 'F1 也没有把 D1 同码流的时间压到目标内。'
    baseline='主矩阵中没有任何一个版本同时达到四项指标。'
    valid=[t for t in ship if timing(t)<=102.5 and rate(t)<=-1.20]
    if valid:baseline='主矩阵达到四项指标的版本为 '+'、'.join(valid)+'。'
    text=f"""# 阶段评价、源码与复核

## 研发结论

**{baseline}** 最接近 W1 压缩率且消除了显式紧邻真值与当前行寻址的版本为 C1。它的主窗收益 {pct(rate('C1'))}，解码时间 {timing('C1'):.3f}%，最慢点 {timing('C1',k='maxpoint'):.2f}%，逻辑定长 8,192 B，额外状态 264 B。收缩数据布局并没有自动缩短解码时间。

在主窗达到 −1.20% 的正式候选中，D1 兼顾了较少的实际读取。D1 为 {pct(rate('D1'))} 和 {timing('D1'):.3f}%，存储 8,140 B 与 288 B。与 102.5% 的时间目标相差 {timing('D1')-102.5:.3f} 个百分点。独立等价复测的 D1、F1 分别为 {base:.3f}% 和 {fast:.3f}%。{first}

E2 是最轻的部署取舍，时间 {timing('E2'):.3f}%，主窗 {pct(rate('E2'))}，4,058 B 与 168 B。D3 以 4,084 B、288 B 获得 {pct(rate('D3'))} 和 {timing('D3'):.3f}%。D2 在两者之间提供另一个选择。若把 W1 也放入同轮参考，它在本机测得 {timing('W1'):.3f}%。W1 的旧时间只作背景。

**建议把 C1 作为后续架构研究和源码复现入口，D1 作为相近压缩率下更少读取的对照。** 如优先验证低功耗取舍，再选择 E2。应保留 W1 作直接基准。未经正式长窗和硬件综合，不能从当前结果推出处理器更换后、长片、多配置或标准实现的等效收益。

## 对十七节目标中十四个问题的回答

1. **基础信息。** 206 字段来自 127 个指定接口槽，104 个跨族使用，其中 61 个来自同一组历史事件。固定接口的计数可复核。允许任意编码后不存在与位宽无关的唯一独立变量数，统计独立性也没有由源代码确定。第一章给出了任务定义下最小坐标数。
2. **共同结构。** 截断幅值与占用、形状和尺度差、上一访问与同族记录、两时间尺度与前次概率都是基础量的函数。126 个幅值组合对 W1 的相关阈值只分成 32 类。同族不同判断的秩之和接近原数，不能期待简单线性合并就大幅缩表。
3. **简洁构造。** 可共享五个比较形成的地址、三位格值、时钟和双残差矩。分段系数收集后一次可变乘积就能完成概率行映射。没有找到完全去表而保持同等收益的证据。
4. **统一程度。** 一个族级响应提供地址、反馈方向与最终区间。训练也按可见前缀计价。原始语法和上下文搜索仍独立，不能把这一步称为完全统一。
5. **保留和替代。** 快慢概率的有效状态可以从 C1 寻址中删除，但原行作为最终分割的基准仍有强实测价值。简单更换分割舍入效果有限。未给出双极点对所有模型都不可替代的证明。
6. **减少预测层。** 一次分割承接原估计和额外证据；D、E 将原两个数据乘积收集成一个。没有重新训练整套原始 CABAC 或取消原概率递推。
7. **串行依赖。** C1、D4、E 的地址无需有效行与显式前一真值。E2 还删除了分族时间表。保持原语义时，预测分支、更新后当前上下文和算术区间仍受前缀约束，前缀截短也不保证所有辅助历史都能停更。
8. **非时域效率。** 主组压缩优先的有限菜单候选 a302k22 为 −1.2548%，它仅做整数重放。新位置 C1、D1 原生分别为 −0.8905% 与 −0.8474%。不同证据层次分列。
9. **保持 −1.20% 至 −1.50%。** C1 与 D1 主组进入该区间。未达到 −1.35% 和 −1.50% 的综合目标，不能承诺普遍达到 −1.20%。
10. **同时满足时间。** {baseline} 低 QP 的高密度系数区尤其困难。应以第五章中的绝对时间、压力复测和片名敏感性共同判断。
11. **存储。** 已给出所有正式候选的确定性打包实现，8 KiB 与 384 B 可以同时满足。D3、E2 固定表小于 4 KiB。编码逻辑、对齐、指令、端口复制及潜在行缓存另计。
12. **RDO。** 在同一确定路径上，局部新旧价格差的方向与幅度并不固定，有研究价值。固定路径看不到未胜出候选，仍需候选间隔和反事实后缀成本才能识别净收益。暂未改变决策。
13. **相对 W1。** 可证明的工作包括给定观察下的状态界、严格依赖排除、单乘积重构和有限菜单的代价证书。压缩率几乎持平的两个版本没有超越 W1 的整体时间。E2 在另一端减少到 94 个字段、55 个输入槽、145 张表和 725 个位置。
14. **标准化。** 可推进为可重复比较的研究原型。优先验证 C1 的提前寻址、E2 的有界邻接访问及单端口实现下的延迟。必须补充分区边界规范、位深和编译器兼容性、码流标识分配、最坏吞吐与完整测试集。当前标识为实验私用，不能交给普通标准解码器。

## 版本身份和交付方式

所有版本单独编译，完整工程包名为 `E103-版本-HHI.zip`，另有只含 `source/` 的 `E103-版本-source.zip`。建议优先用完整包。单独替换源码时宿主工程应与重训练基准一致，并保留完整包的 Makefile 和构建要求。请勿混用不同包的头文件。源码未自动推送，隔离分支 `codex/atg-e103` 同步文档和派生数据，交付内容以本地归档与 SHA-256 清单为准。

"""+tab(['实现','标识','方法','测试源码摘要','交付源码摘要'],[(t,registry[t if t!='F1'else'D1']['identity'],registry[t if t!='F1'else'D1']['model'],copies[t]['frozen'][:12],identity(t)[:12])for t in [*ship,'F1']])
    text+=r'''
测试之后统一校正了部分 `State.h` 的过期注释，包括七次累积后发布的相位与按族存储的实际内容。仅允许等行数注释替换。测试和交付清单分别保留在 `Final/releases.csv`。C1 交付源码还在隔离工作树重新执行 `make -j`，检查三个应用与冻结的二进制指纹完全相同。独立路径从 ZIP 重新构建时，路径变化可使程序摘要不同，已再查发码与重建。

### 从空目录构建

```bash
unzip E103-C1-HHI.zip
cd HHI
sha256sum --check --status E103-SHA256SUMS
make -j
```

在本机采用 GCC、C++17 与 CMake。默认子构建并发上限为 5，可用 `HHI_JOBS` 覆盖。`bin/release` 下的 EncoderApp、DecoderApp、DecoderAnalyserApp 随正常全工程构建。将 `RACE_INPUT` 指向 832×480、30 Hz、8 位 4∶2∶0 的 RaceHorsesC 原片即可重跑下面的一个三帧点。

```bash
unset HHI_ATG_E81 HHI_ATG_E82 HHI_ATG_E83 HHI_ATG_E84
unset HHI_ATG_E85 HHI_ATG_E9 HHI_ATG_E10 HHI_ATG_E101
unset HHI_ATG_E102 HHI_ATG_E103
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg \
  -c cfg/per-sequence/RaceHorsesC.cfg -i "$RACE_INPUT" \
  -fs 224 -f 3 -q 37 --TemporalSubsampleRatio=1 \
  --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  -b check.bin -o enc.yuv
bin/release/DecoderApp -b check.bin -o dec.yuv
cmp enc.yuv dec.yuv
```

开关统一在 `source/Lib/CommonLib/TypeDef.h`。保留 `CABAC_RETRAINED_INIT`。`JVET_BJUT_ATG_E103` 设为 1 后默认启用，日志核实 `compiled=1 revision=C1 profile=1`，解码器报告同一版本与 profile。使用 `HHI_ATG_E103=0` 前置于编码命令可恢复原始语法，解码器自动识别 SPS。旧实验变量应清除，设为零仍然是已设置。完全关闭用单独工程把同一宏改成 0 并重新构建。此时强制启用会报错。程序身份、非法与冲突值、错配模型、宏关闭及运行时回退均有控制记录。

### 离线复算

解压 `E103-Research.zip` 后进入 `E103`。以下检查无需原片，Lean 工具链版本为 4.36.0。

```bash
sha256sum --check --status SHA256SUMS
python3 -B verify.py
PYTHONPATH=calculator python3 -B -m unittest \
  test_ts_results_ledger.QPResultsTests
g++ -std=c++17 -O2 lab/math103.cpp -o checkmath
./checkmath
g++ -std=c++17 -O2 lab/proofchord.cpp -o checkchord
./checkchord
lean lean/Proof.lean
```

若 C1 完整工程已解压到兄弟目录且构建完毕，运行 `python3 -B smoke.py ../HHI C1` 可直接生成两帧图案和核对冻结指纹。`models` 内有 13 个原生版本的格值和 ROM，F1 与 D1 完全共用模型。复算器逐曲线积分、反解 ROM、复核计时与整数证书。`lab` 保存本地训练和试验源码，依赖既有研究树、观测器和源视频，未附原始训练样本或私有素材。重新拟合需要上述原始条件，已交付编解码程序运行无需训练环境。

## 下一步与正式测试建议

优先把无紧邻显式反馈的地址设计与受限端口并行调度联合研究。低 QP 场景应按最坏工作点成本选型，不能只按平均项数。可进一步研究常用几何比较在 CU 或 TU 入口的提前求值、与原概率递推共用的动态参数，以及保留候选回滚的影子定价。未安排正式全帧实验。

### 脚本需求交接单

请沿用 `scripts/README_批量测试规范.md`，当前只作后续方案参考。

'''
    text+=f"""1. 轮次与源码　`test_ATG_E103`，分支 `codex/atg-e103`，本地 `E103-C1-HHI.zip` 与 `E103-D1-HHI.zip`。发布清单前缀分别为 `{identity('C1')}`、`{identity('D1')}`，方法表见本章。
2. 方法与顺序　原始 Current、W1、C1、D1。C1 和 D1 的 `JVET_BJUT_ATG_E103=1`，标识分别为 `0x6a06`、`0x6d0b`，默认日志核实各自 revision 与 profile=1。
3. 对照与通道　Current `e25ebd60e3df`，身份见 `Trails/identity.json`。W1 来自 `E102-W1-HHI.zip`，清单 `f0d1648bc4c2170c`，`JVET_BJUT_ATG_E102=1`，标识 `0x5d01`。同机同通道，不叠加公共优化。
4. 矩阵　LB_HIGH、NumSignPred=4、步长 1、C/E 七片、QP22/27/32/37，每方法 28 点、共 112 点。正式帧数待决定，建议用每片原始配置。B 类另列。
5. 程序与产物　`make -j`，核验三个应用、SPS、重建和程序身份，保留配置、流、日志、哈希及时间。默认关闭调试统计。
6. 写表与回传　按规范自动汇总，提供 reports、逐点数据和编码与解码 CPU。分量积分、6∶1∶1、C 与 E 分列和七片等权。
7. 验收　当前阶段已做短窗研究，仅交接后续建议，未授权正式全帧或服务器提交。
"""
    write(d/'06_delivery.md',text.rstrip()+'\n')
    write(d/'README.md',f"""# E10.3　基础信息抽象与低依赖 CABAC

{baseline} C1 在 C/E 32 帧固定路径整数重放和原生解码核对中为 {pct(rate('C1'))}，平均解码时间 {timing('C1'):.3f}%，固定 8,192 B，每子流 264 B。新位置两片三帧原生为 −0.8905%。{first} 尚未正式全帧验证。

1. [信息需求与仿射维数](01_information.md)
2. [概率生成、定理和联合资源分配](02_engine.md)
3. [收益、消融和原生验证](03_results.md)
4. [实现和硬件边界](04_resources.md)
5. [逐点 CPU 和稳定性](05_timing.md)
6. [交付与复核](06_delivery.md)

[各阶段数据索引](../results/atg_e103_20261218/README.md)
""")
if __name__=='__main__':deliver()
