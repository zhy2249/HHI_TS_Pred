from analysis import *
from variability import profile
import shutil
where=P(os.environ['S']);f=where/'atg_tq18';v=where/'results/atg_tq18';v.mkdir(exist_ok=True)
final='final'in sys.argv
sel=cfgs if final else ['AI']
def table(xs,col,head):
 def fmt(z):
  if isinstance(z,float):return f'{z:+.4f}' if abs(z)<40 else f'{z:.2f}'
  return str(z)
 return '\n'.join(['| '+' | '.join(head.split())+' |','|'+'|'.join('---' for k in col.split())+'|']+['| '+' | '.join(fmt(i[k])for k in col.split())+' |'for i in xs])
def link(p,marker,nextmarker,text):
 s=p.read_text()
 if marker in s:s=s[:s.index(marker)]+s[s.index(nextmarker,s.index(marker)):]
 start=s.index(nextmarker)
 p.write_text(s[:start]+text+'\n\n'+s[start:])
def register():
 ok=report(strict=final);analyze(final);profile(final)
 if not final:assert len(ok)==24
 if final:assert len(readtab('times'))==72 and len(readtab('rounds'))==504
 num=len(ok);nf=sum(t['n']for t in ok.values())
 assert num==24*len(sel)
 status='完成三配置，另做同核解码复测。'if final else'本次先登记 AI。LB 与 RA 已启动，尚无四点结论。解码计时待主编码结束后单列。'
 catalog=[]
 for c in cfgs:
  for t in titles:
   for m in modes:
    group=[x for k,x in ok.items()if k[:3]==(m,c,t)]
    catalog.append(dict(cfg=c+'_HIGH',seq=t,mode=m,ref='Current' if m!='Current'else 'retrained_6d0082bf',source='TQ18/run/'+m+'/'+c+'_'+t+'_q{QP}/enc.log',verification='dec.log + ok.json',qp='22 27 32 37',frames_per_QP={'AI':4,'LB':32,'RA':33}[c],verified=len(group),imputed=0,status='measured'if len(group)==4 else'pending',table='points.csv'if group else''))
 write(v/'catalog.csv',catalog)
 for name in 'points frames pairs qp curves mean binaries source_change smoke incompatible codecheck rotation rotation_summary long_plan change sensitivity frame_type leave subsets subset_points'.split()+('times rounds timing'.split() if final else []):
  shutil.copy(tab/(name+'.csv'),v)
 means=readtab('mean')
 cmp=table(means,'cfg mode ref bd_y_pct bd_u_pct bd_v_pct bd_611_pct','配置 方法 对照 Y% U% V% 6∶1∶1%')
 title='## 2026-12-22 · TQ18　依赖量化路径隐式传递变换索引与条件换基'
 link(where/'README.md','- 2026-12-22 · [TQ18','- 2026-12-22 · [TQ17','- 2026-12-22 · [TQ18　B0、D0 原生实现与短窗验证](atg_tq18/README.md) · [逐序列、逐 QP 及复杂度](results/atg_tq18/README.md)')
 link(where/'results/README.md','- [TQ18','- [TQ17','- [TQ18　Current、B0、D0 原生四点与重建检查](atg_tq18/README.md)')
 link(where/'TS_Predictor_Results_Ledger.md',title,'## 2026-12-22 · TQ17',title+f'''

[目录](results/atg_tq18/catalog.csv) · [逐序列](results/atg_tq18/curves.csv) · [逐 QP](results/atg_tq18/pairs.csv) · [分量与来源](results/atg_tq18/README.md)。重训练 Current，RaceHorsesC、FourPeople，QP 22/27/32/37。AI_HIGH 4 帧，LB_HIGH 32 帧，RA_HIGH 33 帧。{num}/72 个原生点，{nf} 个逐帧核验，无补点。{status}下列每行按两片等权。没有正式全帧结果。

'''+cmp)
 brief=' '.join(f"{z['cfg']} {z['mode']} 对 Current {z['bd_611_pct']:+.4f}%" for z in means if z['ref']=='Current')
 link(where/'TS_Predictor_Experiment_Log.md',title,'## 2026-12-22 · TQ17',title+f'''

[设计、实测与交接](atg_tq18/README.md) · [逐点记录](results/atg_tq18/README.md)。先实现仅隐式传递的 B0，再将 DQ 分数位、真实语法复价和解码基一致性检查用于 D0。{status}已通过 {num} 个原生点，{nf} 帧。两片等权 6∶1∶1 为 {brief}。AI 单帧轮换核心复核表明编码搜索超出 2% 预算。保留原重训练 Current。未启动正式全帧、服务器任务或历史 DQ8 测试。''')
 table_preview=table(readtab('curves'),'cfg seq mode ref bd_y_pct bd_u_pct bd_v_pct bd_611_pct enc_pct','配置 片名 版本 对照 Y% U% V% 6∶1∶1% 编码时间%')
 more='[逐点计时](times.csv) · [解码轮次](rounds.csv) · [计时汇总](timing.csv)。解码逐点同核预热后六个顺序，点值取中位数比。' if final else '尚未完成统一解码计时。'
 (v/'README.md').write_text(f'''# TQ18　原生短窗查询

[研究说明](../../atg_tq18/README.md) · [实验身份](../../atg_tq18/03_protocol.md) · [矩阵登记](catalog.csv)

{status}以下为 {num} 个主测点、{nf} 个解码帧。未补点，未用历史曲线替代。负 BD-rate 表示节码，编码时间 100% 为同列对照。两片分别来自 C 和 E，本表不能代表完整类别。

## 两片等权

{cmp}

## 分序列

{table_preview}

## 逐点与复算

- [原生点](points.csv) 给出帧数、计费位数、完整文件字节数、kbps、Y/U/V PSNR、进程 CPU 秒、应用秒、墙钟秒、最大 RSS（KiB）、指纹、片段、配置及程序身份。¤decCpu¤ 是带输出及重建检查的运行，仅供追踪。¤Idelta¤ 是编码顺序第一图位数。¤headerCount¤ 只数新扩展。¤trial¤ 与 ¤mode¤ 共同定位运行目录。
- [逐帧](frames.csv) 的 ¤qp0¤ 是命令 QP，¤qp¤ 是实际帧 QP。¤order¤ 为编码顺序，¤poc¤ 为显示序。数据来自 ¤enc.log¤ 的 POC 行与十六进制分量值，核对 ¤dec.log¤ 同 POC 的 MD5。试验材料中的视频和原始码流仅保存在本地。
- [配对点](pairs.csv) · [实际码量与质量差](change.csv) · [四点曲线](curves.csv) · [等权](mean.csv) · [单点替换](qp.csv)。计算调用 ¤ts_results_ledger.py¤。¤qp.csv¤ 仅将对应 QP 换为方法实测值，余三点留在参考曲线。
- [帧型](frame_type.csv) · [逐图及分段](subsets.csv) · [分段逐 QP](subset_points.csv) · [以参考值替换一个 QP](leave.csv) · [费用敏感性](sensitivity.csv)。¤restore_2¤ 按现有字加回每次两位，¤without_sps_extension¤ 按每次名义 24 位估计移除版本费，¤replace_chroma¤ 仅把两个色度分量 PSNR 固定在参考点。三者均不重新优化或编码，不计为新增测量。
- {more} [单帧轮换](rotation.csv) · [单帧中位数](rotation_summary.csv)。
- [LB 与 RA 计划](long_plan.csv) · [程序](binaries.csv) · [源码](source_change.csv) · [码流拒绝](incompatible.csv) · [小块检查](smoke.csv) · [状态与存储](codecheck.csv)。
'''.replace('¤',chr(96)))
 print('registered',num,nf)
def links():
 for p in [*f.glob('*.md'),*v.glob('*.md')]:
  for x in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://'not in x:assert (p.parent/x).is_file(),(p,x)
 print('links checked')
if __name__=='__main__':register();links()
