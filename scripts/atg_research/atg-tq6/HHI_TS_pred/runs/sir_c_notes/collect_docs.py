from pathlib import Path as P
from zipfile import ZipFile,ZIP_DEFLATED
import re,hashlib
F=P(__file__).resolve().parent
U=F.parents[1];D=U/'docs/experiments';C=D/'atg_sir_c'
goal=U/'docs/external_inputs/SIR-C.md'
chapters=sorted(C.glob('[0-9]*.md'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(goal)=='6a542638b4800e676ae14fb2ca6d79a89cd71020501c8e075bcb89a06da5f9c3'
assert len(chapters)==37
toc='\n'.join('- ['+p.read_text().splitlines()[0][2:].replace('　',' ')+']('+p.name+')'for p in chapters)
intro='''# SIR-C　跨事件整数状态与码长保护

[正式六节目标](../../external_inputs/SIR-C.md) · [SIR-A](../atg_sir_shared/README.md) · [SIR-B](../atg_sir_b/README.md)

**按确认研究边界的条件交付。** 优先保留 C3-R 作为独立的规范性理论候选。A 用旁路短幅值集合和排名代替原首位。B 的简单放大与立即归还方案暴露出舍入和负移位问题。C 将候选权重和实际区间倍率统一为整数份额，C3-R 再用参考保护和条件重启限制原始载荷损失。

在同一语义路径、同一独立起讫及本文定义的新终止规则下，每条子流对齐前原始载荷相对 Current 最多增加一位。这个结论允许没有正收益。它不约束最终封装最多增加一位。未证明独立候选稳定获得额外 0.30% 或 0.50% 节码、解码时间降低 5% 或编码时间降低 10%。

第 20 节的条件代入只评价 C4 保留历史 E11-F5 优势的能力。约 0.31% 是在明列格式、子流和费用假设下的历史总位数比较下界，不能算作独立新增收益、实际新编码结果或 BD-rate。旧 F5 不是 TQ5 的同名版本。

## 阅读顺序

- [可逆终止证明](12_tail.md)与[手算例子](16_example.md)给出改动如何落在具体码字上。
- [参考保护](22_guard.md)、[重启](23_credit.md)及[完整执行示意](33_appendix_state.md)定义 C3-R。
- [比较](29_compare.md)、[不可辨识性](30_ceiling.md)、[阶段判断](32_end.md)给出不能继续声称收益的原因。

## 本轮依据

只做源码静态核对、旧结论复核、数学推导、手算与公开研究比较。无新增编解码、轨迹、训练、数值扫描、算法仿真、计时或实测台账。使用 [TQ6 回退身份](../atg_tq6/usage.md)，重训练初始化开启，E10、TQ5、TQ6 均为零。独立原始基准源码树为 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。

| 研究问题 | 源码与历史结论 |
|---|---|
| VCL 入口、终止和输出 | EncoderLib/BinEncoder.cpp 的 start、encodeBinEP、encodeBinTrm、writeOut、finish，DecoderLib/BinDecoder.cpp 的对应处理 |
| 宽度上下界 | CommonLib/Contexts.h 的 getLPS 与 CommonLib/Contexts.cpp 的 m_RenormTable_32 |
| 余数和零位置 | CommonLib/Rom.h 的 g_goRicePosCoeff0，EncoderLib/CABACWriter.cpp、DecoderLib/CABACReader.cpp 的 residual_coding_subblock |
| 对齐、填充和转义 | EncoderLib/EncSlice.cpp、EncGOP.cpp、NALwrite.cpp 和 CommonLib/BitStream.cpp |
| 旧覆盖范围 | [SIR-A 输入和原始比特](../atg_sir_shared/04_data.md)与[首门限范围](../atg_sir_shared/09_matched.md) |
| F5 旧窗口 | [E11 整数价格](../atg_e11/02_engine.md)、[原结果](../atg_e11/04_results.md)、[同机时间](../atg_e11/08_timing.md)、[版本表](../atg_e11/09_delivery.md) |

## 目录

'''
hand='''
## 给脚本窗口的交接说明

1. 轮次与来源　SIR-C，文档分支 codex/atg-tq6。独立说明见本页和正式目标。
2. 方法与顺序　A、C3、C4、C3-R 为理论定义。优先 C3-R，原终止和新终止不可混用。
3. 对照与通道　重训练 Current 作为原规则，保留同等优化的旧实现、直接高精度混合和整段选优三个对照。当前不运行。
4. 测试矩阵　空。本轮的已有 C/E 数字均来自已报告结论，未授权复跑。
5. 程序与产物　没有生产源码、部署二进制或新增模型。交付推导、伪代码、手算和条件界。
6. 写表与回传　不生成正式 RD 曲线、服务器汇总或新实测台账。原始位、条件推论和历史 BD-rate 始终分开。
7. 当前验收　理论阶段按研究边界交付。没有待执行的脚本任务。第 32 节的最小证据需用户另外决定。
'''
(C/'README.md').write_text(intro+toc+'\n'+hand)
for file,anchor,note in [('README.md','- 2026-12-21 · [SIR-B 共享状态','- 2026-12-21 · [SIR-C 跨事件整数状态与码长保护](atg_sir_c/README.md) · [已确认目标](../external_inputs/SIR-C.md) · 理论阶段，未运行实验'),('TS_Predictor_Experiment_Log.md','## 2026-12-21 · SIR-B 共享状态和稳定收益条件','''## 2026-12-21 · SIR-C 跨事件整数状态与码长保护

[目标原文](../external_inputs/SIR-C.md) · [理论报告及交接](atg_sir_c/README.md)。比较旁路短幅值集合和算术区间容量共享两条路径。经整除约束、终止结算和参考保护重构，建议保留 C3-R。在规定格式及固定语义路径下，每条独立子流对齐前至多增加一个原始位。第 20 节对 C4 的历史条件界只衡量保留 E11-F5 优势的可能性。未证明独立的稳定新增收益或整体提速。按研究边界交付，无新算法实验、码流或性能记录。''')]:
 p=D/file;t=p.read_text()
 if note not in t:
    assert t.count(anchor)==1;p.write_text(t.replace(anchor,note+'\n\n'+anchor))
for p in C.glob('*.md'):
 t=p.read_text()
 assert not any(token in t for token in ['/home/','/tmp/','/mnt/','PRIVATE KEY','token='])
 for url in re.findall(r'\]\(([^ )]+)\)',t):
    if not url.startswith('https://'):assert (C/url).is_file(),url
 assert all(x==x.rstrip()for x in t.splitlines())
doc=U.parent/'SIR-C.md'
doc.write_text('# SIR-C　跨事件整数状态与码长保护\n\n'+intro.split('**按确认')[1].split('## 阅读顺序')[0].join(['**按确认',''])+'\n\n'.join(p.read_text().rstrip()for p in chapters)+'\n'+hand)
print('chapters',len(chapters),'local links checked',digest(goal))
print(doc.name,doc.stat().st_size,digest(doc))
print('PDF',digest(U.parent/'SIR-C.pdf'))
