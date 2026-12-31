from shared import *
def build():
 points=by([r for r in table('points')if r['mask']!='0'],'group','case','mask')
 diag=by([r for r in table('qp')if r['base']=='0'],'group','cfg','mask','title','qp')
 clk=by(partial('clock_points'),'group','case','mask')
 intro={6:'前三项分别面向三种合并语法。运动信息和路径可以跨三类语法使用。',4:'仅处理末位置的常规 bin，保留原扫描、后缀旁路和重建。',2:'跳过标志出现前提取信息，不使用当前跳过结果。',5:'只改幅值阈值标志，保留显著性、旁路幅值和符号。',3:'主范围含分量 CBF 和联合色度标志。根标志作为独立扩展。'}
 notes={6:'M＋P 只用参考运动场与合并路径，LB 节码 0.1541%，RA 节码 0.0744%。不需要新增参考像素取样。',4:'C 单开在 RA 只省 0.0072%。加到 FO 上再省 0.0536%，联合关系值得保留。',2:'在 SPM 上加入 V，LB 再省 0.0565%，RA 增码 0.0199%。两片尚不足以支持自动按配置切换。',5:'全开在 LB 的 BQMall 略有增码，Johnny 节码。RA 的 SLP 略优于全开。',3:'在 SFCP 之上加入根 CBF，LB 再省 0.0068%，RA 再省 0.0073%。单测根标志时也需要支付整个实验头开销。'}
 sets=[]
 for g in order:
  a=dict(id=g,title=cn[g],desc=intro[g],tip=notes[g],full=mx(g),extra=short(g)[:-1]if g!=3 else[11,33,34],bits=[dict(id=x,key=name(g,x),text=label(g,x))for x in bits(g)],rows={},delta={})
  for c in cfs:
   a['delta'][c]={f"{q['mask']},{q['base']}":float(q['bd_611_pct']) for q in sums.values()if q['group']==str(g)and q['cfg']==c}
  for m0 in all_order(g):
   r=dict(id=m0,code=tag(g,m0),single=m0 in bits(g),name=name(g,m0),dep=depends(g,m0),size=amount(g,m0),rounds=4 if m0 in important(g)else 2)
   for c in cfs:
    q=core(g,c,m0);ar=[]
    for k,v in cat.items():
     if v['config']!=c:continue
     ix=str(g),k,str(m0)
     p=points[ix];z=diag[str(g),c,str(m0),v['sequence'],v['qp']]
     ar.append([v['sequence'],int(v['qp']),float(p['anchor_kbps']),float(p['rate_kbps']),float(p['delta_pct']),float(z['bd_611_pct']),float(clk[ix]['ratio'])if ix in clk else None])
    r[c]=dict(bd=float(q['bd_611_pct']),C=float(q['BQMall']),E=float(q['Johnny']),wins=int(q['wins']),time=timing(g,c,m0),worst=timing(g,c,m0,'worst_pct'),pts=ar)
   a['rows'][m0]=r
  sets.append(a)
 text=(report/'explorer.tpl').read_text()
 f=stage/'NX-R1.html'
 put(f,text.replace('__RAW__',json.dumps(sets,ensure_ascii=False,separators=(',',':'),allow_nan=False)))
 subprocess.run(['node',lab/'validate.cjs',f],check=True)
if __name__=='__main__':build()
