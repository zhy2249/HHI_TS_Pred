from thirteen import *
def make():
 curves=tab13('bd_summary')
 def curve(k,c,b='Current'):return next(r for r in curves if r['label']==k and r['ref']==b and r['scope']==c)
 times={(x['label'],x['cfg']):float(x['timepct'])for x in tab13('time_summary')}
 sizes={v['label']:int(v['fixed'])for v in tab13('memory')}
 def pct(r):return f'{float(r):.5f}'.replace('-','−')
 def display(k):
  v=[pct(curve(k,g)['bd_611_pct'])for g in ['LB7','LBC','LBE','RAC']]
  c=[f'{times[k,j]:.2f}%'if(k,j)in times else '未同测'for j in ['LB','RA','all']]
  return '| '+' | '.join([k]+v+c+([f'{sizes[k]:,}']if k in sizes else ['未同计']))+' |'
 def detailed(k,g):
  r=curve(k,g);return '| '+' | '.join([k,g]+[pct(r[name])for name in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']])+' |'
 start='''# SIR-D6-13　按条件码长合并上下文的读出规则

## 一　LB 首次达到 3% 后的选择

**相对原始重训练 Current，PrismS 的 LB 七片为 −3.00458%，PrismH 为 −3.01012%。RA 四片 C 分别为 −2.08282% 和 −2.08894%。** 两个冻结候选均按未舍入的 LB 七片四点结果进入成本优化阶段。RA 距离 −3% 仍有约 0.91 个百分点，两版对每单位额外解码时间和固定存储的利用率都明显低于 567。建议保留 PrismH 作能力对照，静态版 PrismS 作低成本重构的参考。两版均独立于 LB、RA 配置切换，原型没有重做视频搜索。

| 方案 | LB 七片 | LB C | LB E | RA C | LB 解码 | RA 解码 | 六点解码 | 固定 B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
'''+'\n'.join(display(k)for k in ['567','A4','Axis4','Axis8','PrismS','PrismH'])+'''

BD-rate 一律用 %，时间以同期同条件 Current 为 100%。每个配置的时间各取三个工作点，码率覆盖 28 个 LB 点与 16 个 RA 点。逐片按 Y、U、V 四点曲线分别计算，再以 6∶1∶1 加权。各片等权，LBC 与 RAC 为相同四个片名，窗口起点和配置不同。

| 候选 | 范围 | Y | U | V | 加权 |
|---|---|---:|---:|---:|---:|
'''+'\n'.join(detailed(k,g)for k in ['PrismS','PrismH']for g in ['LB7','LBC','LBE','RAC'])+'''

直接以原模型 Axis8 为参考重新积分，PrismS 在 LB 和 RA 为 −0.01967%、−0.00868%，PrismH 为 −0.02538%、−0.01493%。LB 七片的增量全部为正收益，RA 三片改善，BasketballDrill 略退。以 567 为直接参考，PrismS 为 −1.05748%、−0.93608%，PrismH 为 −1.06312%、−0.94227%。用 PrismS 为参考，PrismH 在 LB 和 RA 的收益分别为 −0.00571%、−0.00625%，包含额外历史和重新匹配分组的共同影响。

**证据边界**　冻结前只用 BVI-DVC。以原片源隔离 19 源 77 流拟合、4 源 25 流开发。冻结后 6 源 35 流复核，继而固定决策重放 44 条旧短流并独立原生解码。历史基础模型及以往研究接触过部分 BVI 和 CTC 样本，本轮没有使用 CTC 拟合参数、调整结构或选检查点。新增码流由真实整数算术编码及封装生成，计入版本信令。未测试正式全帧、重新搜索视频模式或编码时间。

'''
 put(pub13/'SIR-D6-13.md',start+(lab13/'theory13.md').read_text().strip()+'\n\n'+(lab13/'end13.md').read_text().strip()+'\n')
if __name__=='__main__':make()
