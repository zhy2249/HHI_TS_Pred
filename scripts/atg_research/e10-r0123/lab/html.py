from dashboard import *
def generate():
 status={0:'完整父版包含更多语法。R2、R3 和 NT 没有完整 20 族的结果。请在六项范围内做同范围比较。',7:'原组 3 和 R2 均只开六项时，R2 额外节码 LB 0.3345%、RA 0.4277%。两种配置各 8 个码率点全部改善。',1:'时域信息的条件价值集中在划分和合并。划分也是轻量化损失最大的任务。',2:'参考信息在 LB 的增量较大。RA 中两个片名方向不同，应关注内容依赖。',3:'这里只计分量 CBF 与联合色度标志。R2 与 NT 对该任务的结果很接近。',4:'R3 独立收益仍超过此前各组。NT 在 RA 略优于 R2，提示非时域方向值得保留。',5:'W1 在 LB 仍领先。只用独立训练数据重新估计 W1 权值，也能恢复此前大部分能力。',6:'在相同 BVI 训练来源下，原结构与上一轮 NX 有明显差距。R2 开放输入后两配置均超过原组 3。'}
 labels={'R0':'原组','H':'历史组','R1':'独立组','R2':'开放 R2','NT':'无新增时域 NT','R3':'精简 R3','PRE':'上轮 PRE'}
 diag=idx([q for q in read('qp')if q['reference']=='Current'],'cfg','candidate','title','qp')
 timed=idx(read('clock_points'),'case','method')if hasTime else{}
 p0=idx(read('points'),'case','method')
 ar=[]
 for s in roadmap():
  code=s['stage'];t=s['task'];k=s['method'];label=labels[code]+(str(s['group'])if code in full_names0 else'')
  r=dict(k=k,t=t,label=label,macro=s['profile'])
  for c in cfgs:
   pts=[]
   for key,v in cat.items():
    if v['config']!=c:continue
    q=p0[key,k];clk=timed.get((key,k))
    pts.append([v['sequence'],int(v['qp']),float(q['ref_rate']),float(q['rate']),float(q['delta_pct']),float(diag[c,k,v['sequence'],v['qp']]['bd_611_pct']),float(clk['ratio'])if clk else None])
   sv=cost[c,k,'Current'];r[c]=dict(bd=val(c,k),C=float(sv['BQMall']),E=float(sv['Johnny']),time=clock(c,k),worst=clock(c,k,'peak'),wins=sv['wins'],pts=pts)
  ar.append(r)
 comp={c:{k+'|'+j:[float(q['bd_611_pct']),q['wins']] for (cc,k,j),q in cost.items()if cc==c}for c in cfgs}
 o=dict(names={i:('N'+str(i)+' 'if i in tasks else'')+v for i,v in tname.items()},note=status,rows=ar,comp=comp)
 dest=out/'ER1.html';put(dest,(report/'view.tpl').read_text().replace('__JSON__',json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(',',':'))))
 subprocess.run(['node',lab/'visit.cjs',dest],check=True)
if __name__=='__main__':generate()
