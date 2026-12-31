from prepare_docs import *
def rdtab():
 s=rows('results/summary.csv')
 g=rows('results/curves.csv')
 a=[]
 for cfg in ('LB_HIGH','RA_HIGH'):
    for x,y in [('ref','old1'),('ref','prod1'),('ref','prod2'),('ref','old3'),('ref','prod3'),('old1','prod1'),('old3','prod3'),('prod2','prod3')]:
        h=next(q for q in s if (q['config'],q['anchor'],q['variant'])==(cfg,x,y))
        c=[next(z['bd_611_pct']for z in g if(z['config'],z['anchor'],z['variant'],z['sequence'])==(cfg,x,y,t))for t in ['BQMall','Johnny']]
        a.append([cfg,x,y,fmt(c[0]),fmt(c[1]),*bd(h)])
 return table(['配置','参考','候选','BQMall 加权','Johnny 加权','Y 均值','U 均值','V 均值','两片加权'],a)
def index():
 put(data/'README.md',f"""# E10-M1　结果与来源

[用户工作簿单列](workbooks.md) · [逐点码率及 PSNR](points.md) · [解码时间](timing.md) · [阶段报告](../../atg_e10_mixed/README.md)

主评价为 BQMall 和 Johnny 两片等权，分别代表 C、E。LB_HIGH 32 帧与 RA_HIGH 33 帧分别计算，不代表完整类别或全帧。QP22、27、32、37 无缺点或补点。ref 为独立重训练 Current，old0～3 是父版，prod0～3 是交付版。old0 与 prod0 读取 Current 码流。old2 和 prod2 的计算相同，所有测点的输出码流也相同。

{rdtab()}

## 数据字典

| 数据 | 内容 |
|---|---|
| [用途分组](partition.csv) · [验证目录](catalog.csv) | 每段起点、帧数、QP、角色、来源、输入指纹与设置。legacy 为历史 LB，RA_reference 为复用的 RA 对照，readOnlyCurrent 为已完成的 Current 参考，native 为本轮新编码的参考 |
| [逐点配对](points.csv) · [码流](streams.csv) | 当前对照和候选实际码率、PSNR、哈希、标识和验证帧数。含校验 SEI 的完整文件长度另列，bits 列用于主结果 |
| [逐序列](curves.csv) · [配置平均](summary.csv) | 四点分量及加权 BD-rate，含直接对原模型和 W1 的结果。公共区间和两种实现的最大差异见逐片表 |
| [每片逐 QP](qp.csv) · [逐 QP 平均](qp_avg.csv) | 每次只替换一个实验点，其余用参考值 |
| [分段](segments.csv) · [分段汇总](segments_total.csv) | 按帧内、帧间及时间层统计。near 指 RA 时间层 4～5，lowLayer 指 RA 时间层 0～3 的帧间图像。分层与 inter 重叠。按参考帧比特加权，无 SPS 增量分摊。总结果包含全部 SPS 差异 |
| [筛选点](dev_points.csv) · [筛选均值](dev_summary.csv) · [条件替换](changes.csv) | 只用于判断方法，未加入主验证统计 |
| [程序](builds.csv) · [改动文件](files.csv) · [布局](layout.csv) | 包、八套普通程序和改动文件的 SHA-256。layout 列出评分表和状态实测字节，机器码为相应函数的符号长度 |
| [原生小样本](native.csv) · [原分辨率原生复核](full_native.csv) | 每种方法、帧数、匹配解码、随机访问及码流哈希 |
| [不匹配拒绝](rejection.csv) · [Current 兼容](legacy_dec.csv) | 错误版本必须失败，Current 不携带新标识时应可正确读取 |
| [计时原始轮次](clock_rounds.csv) · [逐点](clock_point.csv) · [汇总](clock_summary.csv) | 只含正式计入的四个本地计时轮次，省略预热。单位秒。CPU 比例以 100% 为相等，paired_pct 为相对对应原版的增量 |

检查总数为 16 个工作点、520 帧输入。独立参考、两版宏 0、两版的三个启用组共 144 次完整解码，4,680 帧均通过逐帧 MD5 和整段重建核验。每一版的每个组有 16 个整数重写点。仅原生复核表中的项目另由原始像素实际编码。原工作簿没有与上述短窗混合。
""")
def timings():
 x=rows('results/clock_summary.csv')
 by=lambda m,cfg:next(q for q in x if (q['method'],q['config'],q['title'])==(m,cfg,'all'))
 rows_=[]
 for n in ['old1','prod1','old2','prod2','old3','prod3']:
    b,r=by(n,'LB'),by(n,'RA')
    rows_.append([n,'%.2f%%'%float(b['ratio']),'%.2f%%'%float(r['ratio']),fmt(b['paired_pct'],2)if n.startswith('prod')else'—',fmt(r['paired_pct'],2)if n.startswith('prod')else'—'])
 return table(['程序','LB 对 Current','RA 对 Current','LB 对本组原版','RA 对本组原版'],rows_)
def mainreport():
 put(doc/'README.md',f"""# E10-M1　组 1 和组 3 的混合训练

[算法及数学依据](algorithm.md) · [训练和选择](selection.md) · [宏、复现与交接](usage.md) · [详细数据](../results/atg_e10_mixed/README.md) · [外部三组结果](../results/atg_e10_mixed/workbooks.md)

**默认保留组 3，组 2 继续使用原 W1。** 原版外部工作簿中，组 3 直接相对组 2 的 LB C/E 平均为 −1.3062%，RA C/D 平均为 +0.4154%。本轮在两片短窗内，微调组 3 直接相对 W1 的 LB 和 RA 平均分别为 −0.9093% 和 −0.2746%。两种测试范围不同，不能由两组结果相减推算正式全帧增量。组 1 用作纯时域信息的独立对照。

## 压缩效率

old 为原包，prod 为 E10-M1。ref 是独立重训练 Current。BQMall 与 Johnny 各四个 QP。按片名先算 Y、U、V 分量，再按 (6Y+U+V)/8 加权，最后片名等权。表中每行都是独立配对计算。

{rdtab()}

- 组 1 和 3 在这两个片名的 LB 和 RA 中均比 Current 节码。LB 平均基本保留，BQMall 相对原组 1 和组 3 分别回退 +0.0251% 和 +0.0042%，Johnny 分别节省 0.0485% 和 0.0218%。两片平均不能推出每个内容都会获益。
- RA 的主要变化来自帧间图像。按两片八个点合计，组 1 帧间 VCL 从多用 10,576 bit 变为少用 14,928 bit。组 3 从少用 1,040 bit 增至少用 24,592 bit。低层帧间和时间层 4～5 都有改善。组 1 的帧内 VCL 与原始 Current 相同。此处只做载荷分解，不能当作 BD-rate。
- 在 LB 帧间合计码量上，组 1 和组 3 的节省均略低于原版。这和两片等权四点结果不同，因为高码率点和高码率片名在合计比特中占比更大。观察窗口内的改善主要体现为修复 RA 失配，LB 改变量很小。
- 只有 BQMall 代表 C、Johnny 代表 E。新方案没有正式全帧数据，原 RA 工作簿中回退明显的 BQSquare 也没有在本轮重测。对其它运动强度、间隔、内容和长序列的泛化仍需验证。

## 复杂度

{timings()}

[各轮、逐片和最慢工作点](../results/atg_e10_mixed/timing.md)。主口径为同点四轮进程 CPU 中位数的配置合计比值。W1 控制输出逐字节相同，旧新编译版本的速度差可以帮助判断布局和系统波动。原表中的服务器计时单独保留，不能跨环境相减。未用公共优化抵扣。

## 交付核验

- 以原包为起点，固定 324 个文件及条目顺序。保留 E10Models.inl，改动 8 个源码文件。组 1 与 3 分别用一个固定的模型标识，不以 SPS 重排信息选模型或选采样方式。
- 旧包、新包各四档宏均编译普通编码器及解码器。新包默认值 3 从干净目录运行 make -j 并完成默认全工程构建。组 3 的分析器在 LB、RA 短样本上与普通解码器重建相同。越界宏和不支持的初始化组合拒绝通过预处理。
- 包含宏 0 的 16 个裁剪原生对照、16 个不匹配拒绝和 10 个 Current 兼容检查通过。跨 CRA 起解与连续解码的后 9 帧逐样本一致。完整分辨率原生核验在 BQMall QP37 的组 1 RA33 和组 3 LB32 上完成，与重写的整条码流逐字节一致。
- 其余主测点为固定路径整数重写及原生解码。所有版本的码流均已完整解码并核对重建。新旧 W1 的 16 个主测点均逐字节相同。未启动 DQ8 或大规模全帧测试。

若后续获准做正式复测，优先在原有 RA C/D 集合对比组 3 与 W1，保留组 1 以定位时域贡献，重点跟踪 BQMall、BQSquare 及高低时间层。LB 沿用原七片及相同锚点。这个建议没有触发执行。
""")
if __name__=='__main__':index();mainreport()
