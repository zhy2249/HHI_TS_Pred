from ledger5 import *
def compact():
 rows=[]
 for stem,maker in [('32','signals.csv'),('3','ablation_signals.csv')]:
    for r in csvread(maker):
        if stem=='32':
            g=int(r['group']);e=int(r['rule']);method=('Current'if not g else('W1'if g==2 else 'J3-Add'))+(''if not e else '+F'+str(e))
        else:method=r['method']
        rows.append(dict(window='LB'+stem,sequence=r['sequence'],start=r['start'],frames=stem,qp=r['qp'],method=method,bits=r['bits'],rate_kbps=r['rate_kbps'],Y=r['Y'],U=r['U'],V=r['V'],stream=r['stream'],output=r['reconstruction']if stem=='32'else r['output'],kind=('native'if stem=='3'and r['native']=='1'else 'reference' if method=='Current'else 'integer_replay')))
 for r in csvread('release.csv'):
    if r['rule']!='4':continue
    a=next(i for i in rows if i['window']=='LB32' and i['method']=='J3-Add'and i['sequence'] in r['key']and r['key'].endswith('q'+i['qp']))
    rows.append(dict(a,Y=r['Y'],method='J3-Add+F4',bits=r['bits'],stream=r['stream'],output=r['output']))
 assert len(rows)==104
 write(V/'all_points.csv',rows)
def data_files():
 return ('inputs local short_checks budget anchor native signals positions separate release published checked changes programs clock cost cost_summary support bins coarse perline pooled dual conditional density mark project_display project_entry screen_entry screen_final bank policy pixel closed closed_frames short_signals frames32 ablation_signals ablation_frames control extra_clock extra_cost time_summary feedback_checks propagation all_points paired_points paired_curves qp_diagnostic qp_average summary catalog').split()
def documents():
 ss=setup(True);compact()
 paths=[]
 for file in [q+'.csv'for q in data_files()]+['versions.json','example.json']:
    p=V/file
    assert p.is_file()and '/home/'not in p.read_text()and p.stat().st_size<260000,(file,p.stat().st_size)
    synced(db/file,p.read_bytes());paths.append(file)
 others=table(['窗口','新增机制','对照','Y','U','V','加权'],[[q['window'],q['model'],q['ref'],*[pct(q[k])for k in ledger.BD]]for q in ss if q['ref']=='J3-Add' or q['ref']=='W1'or q['ref']=='J3-Add+F5'])
 synced(db/'README.md',f"""# TQ5 实验结果与数据字典

[报告](../../atg_tq5/README.md) · [实验与数据源清单](catalog.csv) · [基准窗口和输入指纹](anchor.csv) · [单点码率和三分量](all_points.csv) · [直接比较](paired_curves.csv)

## 直接四点结果

以下分别统计 LB32 的 PartyScene 和 KristenAndSara，以及 LB3 的 RaceHorsesC 和 FourPeople。各片 QP22、27、32、37。逐片按 Y、U、V 计算 PCHIP 对数码率差，再作 6:1:1 加权，片名等权。计费比特含实际实验标识、起始码和防竞争字节，排除前后缀 SEI。各行四点齐全，无补点。F3、F5 的 LB3 数据为原生闭环。F1、F2 和 F4 复用同决策的参考码流并替换标识后原生解码。未开启正式全帧实验。

{ct(ss)}

## 检索说明

- [汇总](summary.csv) 和 [逐点配对](paired_points.csv) 记录每行比较自己的参考和被测值。列 file 是研究包 data 目录下对应的来源文件。[四点曲线](paired_curves.csv) 含各分量重叠区间、完整性和工作簿算法核对误差。[逐 QP 替换](qp_diagnostic.csv) 和 [替换均值](qp_average.csv) 只把某个目标点代入锚点曲线，其他三点保留参考，不相加。
- [开发与迁移输入](inputs.csv)、[整数重建一致性](short_checks.csv)、[局部费用](local.csv)、[标记操作数](budget.csv)。local 中 vs_g2_eq_pct 和 vs_g3_eq_pct 只改变分母，正数表示等效节省。F1 每个显式零的判据来自原始行。W1row 为改用校正行，last 仅按末位置分类。所有这些比值均未作为 BD-rate 填入主表。
- [常量及偏移对照](bank.csv)、[分区矩](bins.csv)、[条件贡献](conditional.csv)、[各格充分统计量](density.csv)、[标记单独估计](mark.csv)、[占用支撑](support.csv)、[连续分箱](coarse.csv)。分箱表中的数字为代理而非实际码率。sraw 的 0 表示零且无显著性位，1～4 是零且有显式位对应的四个分箱，10～14 为非零位置。g、h 已含按 J3 码量归一化的权重。
- [滤波前连续筛选](project_entry.csv) 和 [滤波后连续筛选](project_display.csv) 的 C、R、W、J 对应第 2 节的四级信息。其余特征及系数列记录探索结果。[单表](screen_entry.csv)、[输出端](screen_final.csv)、[逐块](pooled.csv)、[投影](dual.csv)、[逐位置](perline.csv)、[候选离散化](policy.csv)。
- [32 帧实际输出](signals.csv)、[逐帧 Y](frames32.csv)、[首帧与后续位置](positions.csv) 和 [分段重算](separate.csv)。[重建复查](release.csv) 含 F4，首帧以外使用原图。完整交付版 F1 复核见 [published](published.csv)。
- [F3 原生记录](closed.csv)、[逐帧传播](closed_frames.csv)、[F5 输入对照](control.csv)、[逐点六版本](ablation_signals.csv)、[逐帧对照](ablation_frames.csv)、[传播均值](propagation.csv) 和 [编解码核验](feedback_checks.csv)。编码进程运行时有其他任务，不用于配对速度比较。
- [同核计时原表](clock.csv)、[逐点时间](cost.csv)、[累计](cost_summary.csv) 与 [补充配对原表](extra_clock.csv)、[逐点](extra_cost.csv)、[汇总](time_summary.csv)。单位为秒，rss 为 KiB。仅同一批内部直接比较。
- [裁剪原生测试](native.csv)、[发布包反馈解码](checked.csv)、[源文件差异与指纹](changes.csv)、[程序指纹](programs.csv)、[交付包](versions.json)、[可复算 4×4 数据](example.json)。计时和前期验证程序与发布程序按实际身份分列。
""")
 header='## 2026-12-20 · TQ5 熵编码信息复用和变换域重建'
 logrow('README.md','- 2026-12-20 · [CabacModelTraining Z1 两折交叉验证]', '- 2026-12-20 · [TQ5 熵编码信息复用和变换域重建](atg_tq5/README.md) · [数据和计时](results/atg_tq5/README.md)')
 logrow('results/README.md','- [CabacModelTraining Z1 两折交叉验证数据]', '- [TQ5 短窗、原生闭环和计时](atg_tq5/README.md)')
 logrow('TS_Predictor_Results_Ledger.md','## 2026-12-20 · CabacModelTraining Z1 两折交叉验证',header+f"""

[全部结果和来源](results/atg_tq5/README.md) · [逐点](results/atg_tq5/all_points.csv) · [逐 QP](results/atg_tq5/qp_diagnostic.csv)。LB_HIGH，QP22、27、32、37，NumSignPred 4，步长 1。LB32 为 PartyScene 和 KristenAndSara，LB3 为 RaceHorsesC 和 FourPeople，各自等权。F3、F5 仅有 LB3 原生闭环，其他候选固定路径重写与原生解码。分量及 6:1:1 均完整，无正式全帧数据。

{others}""")
 print(len(paths),'data tables')
if __name__=='__main__':documents()
