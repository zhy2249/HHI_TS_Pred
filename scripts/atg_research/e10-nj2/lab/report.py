from catalog import *
from rate import led
def pc(v,n=4):return f'{float(v):.{n}f}%'.replace('-','−')if v not in (None,'')else '—'
def row(a):return '| '+' | '.join(map(str,a))+' |'
def grid(h,t):
 z=h.split();assert all(len(r)==len(z)for r in t)
 return '\n'.join([row(z),row(['---']+['---:']*(len(z)-1)),*[row(q)for q in t]])
def handoff():
 return """## 脚本需求交接单

本次仅本地短窗。交接供后续获准复核，不提交服务器作业。

1. 轮次 NJ2，文档分支 `codex/atg-e10-mixed`，独立交付 NJ2-HHI.zip、source.zip 与 NJ2-training.zip。核对 packages.csv 和 files.csv。原工程与 BVI 输入只读。
2. `JVET_BJUT_NJ2_MODE` 集中在 `source/Lib/CommonLib/TypeDef.h`，默认 8 是 M34，6 是 M30，116 和 148 分别仅开 M30、M34 后三项。1 为原组三 R，2 为 H，3 为 Pr。对照 modes.csv 和 links.csv 核对 mode、identity 与哈希。相同物理开关只运行一次。
3. 0 为重训练 Current。R、H、Pr 还可复用 NJ1 对应码流。主时间基准为原始 Current、ER1 原程序集和本工程的 R。计时关闭无关优化，不含输出视频。相同机器同核交替、前置预热，CPU 取每点中位数后聚合。
4. 主、补、追加窗在 cases.csv，共 48 点 × 350 个模式。LB_HIGH 32 帧、RA_HIGH 33 帧，QP22、27、32、37。后验扩展窗口在 later_cases.csv，保持同一确认的模型，不混合样本口径。
5. 用 `HHI_JOBS=4 make -j` 完整构建，需 EncoderApp、DecoderApp、DecoderAnalyserApp。核验重建和逐帧 MD5，最高六个固定核心解码。拟合仅在独立副本使用 BVI-DVC，最高两个训练器。
6. reports/ 内按片交付逐点码量、Y/U/V PSNR、参考、程序和文件指纹、校验状态与 CPU 秒。先算四点分量 BD-rate，再按 6∶1∶1 和片间等权汇总。对 Current、R 和 H 分开重算。
7. 本轮不做正式全帧。优先运行数据包 `python3 -B recheck.py` 检查各表。训练复核按独立包说明执行，常规测试无须重新拟合。""".replace('`',chr(96))
def write_report():
 d0=idx(get('direct'),'trial','ref','window','cfg')
 fam=idx(get('resources'),'family');cat0=idx(get('catalog'),'name')
 tt=idx(get('timing'),'block','trial','ref','cfg')
 full0=idx(get('later_summary'),'group','trial','ref')
 ab=idx(get('attribution'),'family','window','cfg','task')
 em=idx(get('activity'),'family','part','window','cfg')
 ff=idx(get('factor_direct'),'trial','ref','window','cfg')
 def tag(n,scope='ALL'):return aliases[n+'-'+scope]
 def rates(n,part='ALL',b='Current',window='main',digits=4):
  return [pc(d0[tag(n,part),tag(b,part)if b!='Current'else b,window,k]['bd_611_pct'],digits)for k in cfgs]
 def clocks(n,part='ALL'):return [pc(cat0[tag(n,part),][k+'_cpu'],2)for k in cfgs]
 def allcost(ns,part='ALL'):
  return grid('版本 模式 表数 权值B 主LB 主RA LB对R RA对R LB对H RA对H LB时间 RA时间',[[n,v['id'],v['tables'],v['weight_B'],*rates(n,part),*rates(n,part,'R',digits=5),*rates(n,part,'H',digits=5),*clocks(n,part)]for n in ns for v in [cat0[tag(n,part),]]])
 def contrast(ns,part,b):
  return grid('版本 参考 主LB 主RA 补LB 补RA 追加LB 追加RA 胜点 平点',[[n,b,*[x for w in sets for x in rates(n,part,b,w,5)],*[sum(int(d0[tag(n,part),tag(b,part),w,c][k])for w in sets for c in cfgs)for k in ('wins','ties')]] for n in ns])
 def cross(ns,part):
  a=[]
  for n in ns:
   u=tag(n,part)
   for b in ('Current','H'):
    v=tag(b,part)if b!='Current'else b
    a.append([n,b,*[pc(full0[g,u,v]['bd_611_pct'],5)for g in ('LB7','RAC','newLB','newD')]])
  return grid('方案 参考 LB七片 RA四片C 新增三片LB 单片BQSquare',a)
 name0=['R','H','Pr','M26','M28','M30','M32','M34','M36','PrM','Hist']
 groups0=['R','H','M30','M34','Private','Equal','Mask','Pooled','Solo','C0','C1','Hist']
 name1=['R','H','M30','M34','PrM','Equal','Private','Pooled']
 effect=[]
 for n in ('M30','M34'):
  for j in range(1,5):
   a0=[ab[n,'main',c,str(j)]for c in cfgs]
   effect.append([n,topic[j-1],a0[0]['mode'],a0[0]['n'],*[pc(v[z],5)for z in ('alone','vs_old','last','without_header')for v in a0],*clocks(n,str(j))])
 children=grid('方案 任务 模式 表数 LB单开 RA单开 LB对R RA对R LB末加 RA末加 LB扣标识 RA扣标识 LB时间 RA时间',effect)
 const=[]
 for n in ('M30','M34'):
  for act in ('on','abs','sign','both'):
   u=n+'_'+act+'-minus1'
   a0=[ff[u,'Current',w,c]for w in sets for c in cfgs]
   change=[ff[u,n+'_both-minus1','main',c]for c in cfgs]
   const.append([n,act,*[pc(q['bd_611_pct'],5)for q in a0+change]])
 factor=grid('支撑 处理 主LB 主RA 补LB 补RA 追加LB 追加RA 主LB对both 主RA对both',const)
 costs=grid('版本 首项 后三项 共享 三项共用 权值B 控制估B LB四项均读 RA四项均读 LB次级均读 RA次级均读 最大查表 额外历史',[[q['family'],q['first'],q['secondary'],q['shared'],q['triple'],q['weight_B'],q['control_est_B']or'—',*[f"{float(q[c+'_avg_per_n1']):.2f}"for c in cfgs],*[f"{float(em[q['family'],'minus1','main',c]['per_active']):.2f}"for c in cfgs],max(int(q[c+'_peak'])for c in cfgs),q['history']]for n in groups0+['PrM']for q in [fam[n,]]])
 tmain=grid('方案 直接参考 配置 时间比 分轮低 分轮高 较快点 去一点最低 去一点最高 最慢点比 最慢工作点',[[v['trial'],v['ref'],v['cfg'],*[pc(v[k],2)for k in ('pct','low','high')],v['faster']+'/8',*[pc(v[k],2)for k in ('leave_low','leave_high','peak')],v['worst']]for v in get('timing')if v['block']=='main'and v['trial']in ('M30-ALL','M34-ALL')])
 tsec=grid('后三项 参考 LB解码 RA解码',[[n,ref,*[pc(tt['rear',tag(n,'minus1'),tag(ref,'minus1'),c]['pct'],2)for c in cfgs]]for n in ('M30','M34','Mask','Private')for ref in ('R','H','Equal')])
 syntax=grid('候选 范围 模式 LB总 RA总 LB对R RA对R LB对H RA对H LB时间 RA时间',[[n,part,cat0[tag(n,part),]['id'],*rates(n,part),*rates(n,part,'R',digits=5),*rates(n,part,'H',digits=5),*clocks(n,part)]for n in ('R','H','M30','M34','PrM')for part in ('Six','Full')])
 signals=grid('字典 窗口 配置 活跃非零单元 跨任务共用 反向共用 反向读取占比',[[t['dictionary'],panel.get(t['window'],'BVI'),t['cfg'],t['active_cells'],t['shared_cells'],t['opposite_cells'],pc(t['opposite_pct'],2)]for t in get('support')if t['window']in ('main','bvi')])
 comp=grid('方案 范围 配置 Y U V 6∶1∶1',[[n,h,c,*[pc(d0[tag(n,h),'Current','main',c][k],5)for k in led.BD]] for n in ('R','H','M30','M34') for h in ('minus1','ALL')for c in cfgs])
 counts=len(get('later_points'));h=handoff();put(release/'Handoff.md',h+'\n')
 body=(lab/'report.md.in').read_text()
 for key,content in dict(main=allcost(name0),children=children,secondary=allcost(groups0,'minus1'),mechanism=contrast(['M30','M34','Pooled','Solo','Equal','Private','Mask'],'minus1','H'),choice=contrast(['M26','M28','M30','M32','M34','M36','PrM','Hist'],'ALL','H'),other=allcost(['Focus','Rear','C0','C1','C2','RefU','Wide','Tight','Fast','Equal','Private','Pooled','Solo','Mask']),factor=factor,syntax=syntax,extension=cross(name1,'ALL'),more=cross(['R','H','M30','M34','Equal','Private','Pooled','Solo'],'minus1'),costs=costs,tmain=tmain,tsec=tsec,signals=signals,comp=comp,handoff=h,later=str(counts)).items():
  assert '@'+key+'@' in body,key
  body=body.replace('@'+key+'@',content)
 assert not re.search(r'@[a-z]+@',body)
 put(release/'NJ2.md',body)
if __name__=='__main__':write_report()
