from sixteen import *
def rows(x):return '\n'.join('| '+' | '.join(str(z)for z in y)+' |'for y in x)
def fmt(x):return f'{float(x):.5f}'.replace('-','−')
def run():
 rates={(q['label'],q['ref'],q['scope']):q for q in tab16('bd_summary')}
 sizes={r['label']:int(r['fixed'])for r in tab16('memory')}
 cpu={(q['label'],q['cfg']):float(q['timepct'])for q in tab16('time_summary')}
 def gross(k):
  return [k]+[fmt(rates[k,'Current',s]['bd_611_pct'])for s in ['LB7','LBC','LBE','RAC']]+[f"{cpu[k,s]:.2f}"if(k,s)in cpu else '未同测'for s in ['LB','RA','all']]+[f"{sizes[k]:,}"if k in sizes else '未同计']
 def part(k,s):
  return [k,s]+[fmt(rates[k,'Current',s]['bd_'+q+'_pct'])for q in ['y','u','v','611']]
 intro='''# SIR-D6-16　对最终预测联合计价，合并基础分数与路径修正

## 一　结果和取舍

**Sum512 的短窗 BD-rate 为 LB 七片 −3.05897%、RA 四片 C −2.11364%。Sum384 对应为 −3.04281% 和 −2.09993%。** 两版使用相同配置边界，各自只保留一套参数。Sum384 完整固定模型从 Arc384 的 71,764 B 降至 63,835 B。Sum512 从 Arc512 的 90,356 B 降至 88,021 B。当前主要进展是规定短窗上的节码和完整模型存储，解码时间差异较小。BVI 历史复核存在回退，RA 和单位资源效率仍未达成目标。

| 版本 | LB 七片 | LB C | LB E | RA C | LB 解码 | RA 解码 | 六点解码 | 固定 B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
'''+rows(gross(k)for k in ['567','A4','Arc384','Arc512','Sum384','Sum512'])+'''

BD-rate 与解码比单位为 %。Current 为原始重训练 CABAC 基线。LB_HIGH 为 C/E 七片各 32 帧，RA_HIGH 为同名四片 C 各 33 帧。QP 22、27、32、37。每片以四点曲线独立计算 Y、U、V，再按 6∶1∶1 组合，最后按片名等权。两个配置的同名序列有不同时间起点。测试范围属于旧决策固定、实际整数重放和原生解码。新的编码决策、全帧外推和完整编码复杂度都没有得到验证。

| 方案 | 范围 | Y | U | V | 加权 |
|---|---|---:|---:|---:|---:|
'''+rows(part(k,s)for k in ['Sum384','Sum512']for s in ['LB7','LBC','LBE','RAC'])+'''

| 方案 | 直接参考 | LB 七片 | RA 四片 C |
|---|---|---:|---:|
'''+rows([k,h,fmt(rates[k,h,'LB7']['bd_611_pct']),fmt(rates[k,h,'RAC']['bd_611_pct'])]for k in ['Sum384','Sum512']for h in ['567','A4','Arc384','Arc512','Sum384']if k!=h)+'''

均相对于表中对应参考重新积分。Sum512 对 Arc512 的 11 条曲线全部改善。Sum384 对 Arc384 的 LB 全部改善，RA 改善 3 条。每次去掉一条 LB 序列，对 Current 的其余六片平均值在 Sum384 上为 −3.16831% 至 −2.96702%，在 Sum512 上为 −3.18644% 至 −2.98094%。两版各有 4 条 LB 序列达到 3%，不能把七片结果外推到新的片源组合。CTC 不参与本轮参数拟合、结构或检查点选择。历史模型和既往分析接触过这些样本。

'''
 a={(int(q['target']),q['cfg']):q for q in tab16('scopes')if q['model']=='Arc384'and q['op']=='1'}
 families=['块划分','合并模式','Skip','末位置','幅值','残差及联合色度','预测与运动','变换量化与滤波控制','残差标志及系数']
 method=(lab16/'method16.md').read_text().replace('{{families}}',rows([f'N{i+1:02d} '+name]+[fmt(a[i,cfg][t])for t in ['current','loss','cross']for cfg in ['LB','RA']]for i,name in enumerate(families)))
 z=[['开发 '+r['cfg'],'Sum'+r['engine'],'Arc'+r['engine'],fmt(r['gain']),fmt(r['integer']),'见逐流表']for r in tab16('trial_score')if(r['engine'],r['model'])in [('384','Z4_71'),('512','Z1_71')]]
 z.extend([[('保留流 'if r['sample']=='check'else'CTC ')+r['cfg'],r['label'],r['ref'],fmt(r['gain']),fmt(r['file']),r['win']+'/'+r['n']]for r in tab16('fee_total')])
 end=(lab16/'notes16.md').read_text().replace('{{charges}}',rows(z))
 end=end.replace('{{times}}','相对同批 Arc384 与 Arc512，两版分别为 99.67% 和 99.97%。在各工作点分别剔除任意一轮，取各点的最小和最大比值后再平均，得到 99.34%～100.01%、99.70%～100.24%。两者均跨越等时位置，暂不能认定获得稳定加速。最坏点相对 Current 分别为 124.97% 和 124.65%。这些范围衡量计时敏感性，未计算统计置信区间。')
 end=end.replace('{{limits}}',rows([r['cfg'],r['label']]+[f"{float(r[k]):.2f}"for k in ['value_time','value_fixed','limit_time']]+[int(float(r['limit_bytes']))]for r in tab16('value567')if r['label']!='567'))
 put(pub16/'SIR-D6-16.md',intro+method.strip()+'\n\n'+end.strip()+'\n')
if __name__=='__main__':run()
