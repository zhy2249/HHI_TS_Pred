from census import *
def get(file):return read(out/(file+'.csv'))
def summarize():
 d=[];sig=[];old={t['base']:t for t in read(data/'history.csv')}
 for i,t in rows.items():
  fb,ip=frameinfo(i);q=next(u for u in get('points')if int(u['i'])==i and u['tag']=='D0')
  a=next(u for u in get('ablation')if int(u['i'])==i and u['tag']=='DC')
  x=next(u for u in get('points')if int(u['i'])==i and u['tag']=='B0')
  s=next(u for u in get('splice')if int(u['i'])==i and u['tag']=='D0-A'and u['solver']=='one')
  sub=[u for u in pics if int(u['i'])==i and u['slice']=='I']
  count=sum(ip);assert len(sub)==count
  p=float(q['raw']);avg=pct(i,24);one=pct(i,int(q['paid']));B0=float(x['raw'])
  n=dict(i=i,case=t['case'],role=t['role'],cfg=t['cfg'],title=t['title'],qp=t['qp'],sliceQP=sub[0]['qp'],whole=int(t['whole_bits']),nI=count,Ibits=int(sum(fb[ip])),firstBits=fb[0],raw=p,local=float(q['local']),post=float(q['post']),alt=float(q['alt']),B0=B0,implicit=float(a['raw']),single=float(s['raw']),first=float(q['first']),later=float(q['other']),I=float(q['Is']),Ilocal=float(q['Is_e']),Ipost=float(q['Is_f']),Iprice=float(q['Is_r']),Ione=float(s['Is']),B=float(q['Bs']),Bpost=float(q['Bs_f']),P0=float(q['poc0']),cost24=avg,net24=p-avg,perUse=one,risk05=p-avg-.05*one,risk10=p-avg-.10*one,uses=int(q['paid']))
  assert np.isclose(n['first']+n['later'],p)and np.isclose((n['I']*n['Ibits']+n['B']*(n['whole']-n['Ibits']))/n['whole'],p)
  d.append(n)
  census=feat(i);take=(census[:,6]>=0)&(census[:,7]>=np.where(census[:,5],16,7))
  z=census[take]
  hb=old.get(t['stream_sha']);ms=10*(float(hb['cpu0'])+float(hb['cpu1'])) if hb else None
  sig.append(dict(i=i,case=t['case'],activeOld=int(take.sum()),oldNZ=int(sum(z[:,7])),oldMTS=int(sum(census[:,6]>=0)),earlierIndex=int(z[:,10].sum()),readout=n['uses'],oldBudgetMs=ms or '',nsPerNZ=ms*1e6/sum(z[:,7]) if ms is not None else ''))
 write('report',d);write('resources',sig)
 keys='raw local post alt B0 implicit single first later I Ilocal Ipost Iprice Ione B Bpost P0 cost24 net24 perUse risk05 risk10'.split()
 y=average(d,'public_mean',[],keys)
 v=[]
 for k,ix in groups().items():
  u=[t for t in d if t['i']in ix];typ=next(a for a in y if a['split']==k)
  r=lambda k:np.array([t[k]for t in u])
  e=dict(group=k,framesI=sum(r('nI')),n=len(u),incidence=100*typ['first']/typ['raw'],maximum=r('raw').max(),minimum=r('raw').min(),pooled=r('raw')@r('whole')/r('whole').sum(),median=np.median(r('raw')),positive=sum(r('raw')>0),hits=sum(r('raw')>=.2),postpositive=sum(r('post')>0),posthit=sum(r('post')>=.2),Ihit=sum(r('I')>=.2),Iposthit=sum(r('Ipost')>=.2),used=sum(r('uses')),marginBit=(typ['raw']-.20)/typ['perUse'])
  v.append(e)
 write('statistics',v)
 z=[]
 for t in sorted(set(u['title']for u in d)):
  part=[u for u in d if u['title']==t]
  z.append(dict(title=t,points=len(part),**{k:np.mean([u[k]for u in part])for k in keys}))
 write('titles',z)
 print('title balance',np.round([np.mean([x[k]for x in z])for k in ['raw','local','post','I','B']],5))
 for k in ['learn','select','LB8','RA1','eval','LB21','RA5','L26']:
  e=next(t for t in v if t['group']==k);r=next(t for t in y if t['split']==k)
  print(k,np.round([r[h]for h in 'raw local post B0 implicit single net24 risk05 risk10'.split()],5),e['hits'],e['postpositive'],e['Ihit'])
if __name__=='__main__':summarize()
