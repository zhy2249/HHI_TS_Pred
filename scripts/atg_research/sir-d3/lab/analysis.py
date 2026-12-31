from freeze import *
follow=pointer(root/'supplement.json')['models']
analytic=pointer(root/'formula.json')['plans']
allnames=plans+extra+follow+analytic
cases=get('cases');points=ctcs();avail=idx(get('availability'),'case')
kind={7:'N07.1',19:'N07.2',6:'N07.3-6',3:'N02.1',5:'N02.2',4:'N02.3'}
title={7:'运动信息',19:'其他预测等',6:'预测模式',3:'合并标志',5:'高级合并',4:'合并索引'}
parts={'N07':[7,19,6],'N02':[3,5,4],'pair':core}
hl='tI_F8-skip F2_6-skip P1_6-skip F1_6-skip tI_F8 cX14 cY11 rH25_18 tI_F8-T3 P1_6-T3 F1_6 F1_6-T3 F2_6 F2_6-T3 J2_6-T3 C4_four U5_6-T3 tI_F8-auto P1_6-auto F1_6-auto F2_6-auto F2_6-safe F2_6-bit J2_6-safe'.split()
def stage(n):return 'follow' if n in follow+analytic else 'pre'
def summary(v):
 m=lambda k:mean([r[k]for r in v])
 result=dict(points=len(v),parent=m('parent'),saved=m('saved'),increment=m('increment'),ret=100*m('saved')/m('parent') if m('parent')>0 else '',all567=m('all567'),overall=m('overall'),min_change=min(r['increment']for r in v),max_change=max(r['increment']for r in v),better=sum(r['increment']>1e-9 for r in v),kl=m('kl'),alignment=m('kl')+m('increment'),same=m('same'))
 return result
def analysis():
 org=idx(get('baseline'),'case','group')
 ref=idx(get('d1'),'case')
 ls=idx(get('valid')+get('adjusted')+get('router')+get('follow')+get('lift'),'model','group','cid')
 assert len(ls)==len(allnames)*(4*64+2*36)
 ct=[];mean0=[];qp=[];sample=[];unit=[];sens=[]
 for name in allnames:
  buckets=co.defaultdict(list);lsb=co.defaultdict(list)
  for i,r in enumerate(cases):
   case=r['case'];cid=str(i);cfg=r['cfg'];w=r['window'];den=int(r['ref_bits'])
   full=avail[case,]['full']=='1'
   parent=float(ref[case,]['baseline567']);out={}
   for g in core:
    tg=str(g);key=name,tg,cid
    if key not in ls:assert not full and g in [7,19];continue
    b=ls[key];anchor=org[case,tg]
    assert int(b['n'])==int(anchor['n']) and abs(float(b['base'])-float(anchor['base']))<1.e-6 and abs(float(b['old'])-float(anchor['bits']))<1.e-6 and cfg==('RA'if b['cfg']=='1'else'LB')
    a0,b0,c0,k0=map(float,[b['base'],b['old'],b['cost'],b['kl']])
    if name==old:assert b0==c0 and float(b['equal'])==int(b['n'])
    out[g]=((a0-b0)*100/den,(a0-c0)*100/den,(b0-c0)*100/den,k0*100/den,float(b['equal']),int(b['n']))
   def group(gg):
    a1,b1,d1,k1,c1,n1=map(sum,zip(*(out[g]for g in gg)))
    return dict(parent=a1,saved=b1,increment=d1,all567=parent,overall=parent+d1,kl=k1,same=100*c1/n1 if n1 else 100,events=n1)
   for part,gg in parts.items():
    if part!='N02'and not full:continue
    x=dict(model=name,stage=stage(name),part=part,case=case,cfg=cfg,window=w,seq=r['seq'],start=int(r['start']),qp=int(r['qp']),ref_bits=den,**group(gg));ct.append(x)
    if w in ['main','extra']:
     buckets[part,cfg,w].append(x);buckets[part,cfg,'both'].append(x)
    if part=='N02':
     for scope in r['pools'].split():buckets[part,cfg,scope].append(x)
   if full and w in ['main','extra']:
    for g in core:lsb[g,cfg].append(group([g]))
  for (pt,cfg,sc),vals in buckets.items():
   a=dict(model=name,stage=stage(name),part=pt,cfg=cfg,sample=sc)
   mean0.append(dict(**a,**summary(vals)))
   if sc in ['both','LB7','RAC']:
    for k,xx in sorted(by(vals,lambda x:x['qp']).items()):qp.append(dict(**a,qp=k,**summary(xx)))
    vv=by(vals,lambda x:(x['seq'],x['start']))
    for (seq,start),xx in vv.items():
     assert sorted(r['qp'] for r in xx)==[22,27,32,37]
     sample.append(dict(**a,seq=seq,start=start,**summary(xx)))
    if pt=='pair':
     ag=by(vals,lambda x:x['seq'])
     for omit in ['-',*ag]:
      y=[summary(v)['increment']for k,v in ag.items()if k!=omit]
      sens.append(dict(model=name,cfg=cfg,omitted=omit,titles=len(y),change=mean(y)))
  for (g,cfg),vals in lsb.items():unit.append(dict(model=name,stage=stage(name),part=families[g],id=kind[g],group=g,task=title[g],cfg=cfg,**summary(vals)))
 save('points',ct);save('gains',mean0);save('by_title',sample);save('by_qp',qp);save('breakdown',unit);save('sensitivity',sens)
 corr=[]
 data=idx(mean0,'model','part','cfg','sample')
 for q in mean0:
  k=q['model'];nk=k.split('-')[0]
  if k==nk:continue
  row=data[(nk,q['part'],q['cfg'],q['sample'])]
  corr.append(dict(model=k,part=q['part'],cfg=q['cfg'],sample=q['sample'],ref=q['parent'],compressed=row['saved'],aligned=q['saved'],compression=row['increment'],adjustment=q['saved']-row['saved'],net=q['increment'],retained=q['ret']))
 save('attribution',corr)
 for name in hl:
  q=[data[name,'pair',c,'both']for c in ['LB','RA']]
  print(name,*[round(t[k],5)for t in q for k in ['ret','increment','overall','better']])
if __name__=='__main__':analysis()
