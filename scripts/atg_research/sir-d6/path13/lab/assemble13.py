from thirteen import *
src=(lab12/'publish12.py').read_text()
def shift(x):
 return x.replace('from twelve','from thirteen').replace('6e4dacece06530f8ffdbdc2ab23dd45bb573b20f','f95b83153b8a6fd6679d65a521d66d9ac6491d50').replace('sir_d6_12','sir_d6_13').replace('SIR-D6-12','SIR-D6-13').replace('sir_d6_11','sir_d6_12').replace('SIR-D6-11','SIR-D6-12').replace('tab12','tab13').replace('tb12','tb13').replace('pub12','pub13').replace('work12','work13').replace('Axis4','PrismS').replace('Axis8','PrismH').replace('Pulse8','Axis8')
s=shift(src[:src.index('for key in ')])
s+="""for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic fee_total fee_points fee_clips fee_qp capacity sections load channel phase test_score private columns lloyd bound_summary bound_clips'.split():
 pending[z/(key+'.csv')]=(tb13/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-13　按条件码长共享上下文读出

[数学、算法和实验](../../../atg_e10_mixed/sir_d6_13.md) · [冻结版本](catalog.csv) · [参考窗口](panel.csv) · [复核](match.csv) · [错用身份](negative.csv)

## 独立四点与成本

- [短窗汇总](bd_summary.csv) · [逐片曲线](bd.csv) · [逐点码量与 PSNR](ctc.csv) · [单点](raw_rate.csv) · [对各参考逐点差异](point_differences.csv)。直接积分，负 BD-rate 表示节码。
- [单 QP 替换汇总](qp_summary.csv) · [逐片逐 QP 替换](qp.csv) · [去片敏感性](stability.csv)。一次只换一个点，行间不可相加。
- [原生解码](time_summary.csv) · [六个工作点](time_points.csv) · [原始记录](times.csv) · [计时敏感性](sensitivity.csv) · [内存](memory.csv) · [编译布局](sections.csv) · [对 567 的单位资源收益](value567.csv)。
- [BVI 复核](bvi_charges.csv) · [35 条流](bvi_bits.csv) · [名义增量与实际单点](fee_total.csv) · [逐片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [名义能力](capacity.csv)。
- [访问](load.csv) · [逐点覆盖](traffic.csv) · [各角色名义增量](channel.csv) · [旁路转入核验](ep.csv)。增量按相对 Axis8 多省的码量除以 Current 码量，正值有利。

## 训练与开发

[BVI 任务共享](phase.csv) · [单独编号或缩放](private.csv) · [八个读出方向](columns.csv) · [按二次型共享](lloyd.csv) · [整数对照](test_score.csv) · [紧凑实现](bound_summary.csv) · [分片开发结果](bound_clips.csv)

拟合 19 源，开发 4 源。PrismS 对应 id 3，PrismH 对应 id 13。冻结后复核 6 源 BVI 和已有 CTC 44 点。早期方案有历史暴露，不据此证明未见数据上的稳定收益。'''
"""
s+=shift(src[src.index('assert not any(f.exists()'):src.index('def entry(')]).replace('直传符号与相对位置','码长加权的上下文共享').replace('直传符号的独立增量与成本','静态版与单时钟版的改进和开销').replace('直传符号的因果预测','上下文读出共享与效率约束').replace('在两个原等概率任务上按方向累计已解符号的乘积。PrismH 和 PrismS 分别对 Axis8 和 Pulse4 直接积分，两种配置都改善。PrismH 的 LB 七片仍未达到 −3%。首帧贡献较高，未外推全帧收益。','用真实路径二阶代价合并上下文读出。PrismS 和 PrismH 分别对 Axis8 重新积分，LB 七片全部改善。两版 LB 均首次达到 −3%，RA 未到，单位额外时间与单位固定存储的收益仍低于 567。进入结构优化阶段。')
s+=shift(src[src.index('def entry('):])
put(lab13/'publish13.py',s)

