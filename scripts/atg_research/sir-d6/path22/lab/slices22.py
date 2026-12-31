from twentytwo import *
def pics(log):
 return [dict(poc=int(a),tid=int(b),nal=c,picture=d,sliceQP=int(e))for a,b,c,d,e in re.findall(r'^POC\s+(-?\d+)\s+LId:\s*0\s+TId:\s*(\d+)\s+\(\s*(\w+),\s*([IBP])-SLICE,\s*QP\s+(-?\d+)',log.read_text(),re.M)]
def source():
 out=[]
 for part in ('train','select','check'):
  fm={}if part=='check'else by(tab22('frames_'+part),lambda r:r['i'])
  for i,z in co.items():
   if z['part']!=part:continue
   lg=root/'work/bvi'/i.zfill(3)/'run.log';x=pics(lg)
   assert len(x)==int(z['frames'])
   assert x[0]['picture']=='I' and x[0]['poc']==0
   if part!='check':
    assert all(int(v['tid'])==a['tid']and v['zeros']==v['prefix']for v,a in zip(fm[i],x,strict=True))
   out.append(dict(part=part,i=i,seq=z['seq'],cfg=z['cfg'],qp=z['qp'],frames=z['frames'],first=x[0]['nal'],second=x[1]['nal'],poc=x[1]['poc'],tid=x[1]['tid'],pic=x[1]['picture'],q=x[1]['sliceQP'],numI=sum(u['picture']=='I'for u in x),hash=sha(lg)))
 return out
def split(w,n):
 from streams import nal,typ,count
 a=nal(w);b=[8*(len(p)+len(v))for p,v in a if typ(v)&8]
 overhead=sum(8*(len(p)+len(v))for p,v in a if not(typ(v)&8)and typ(v)not in(5,6))
 assert len(b)==n and sum(b)+overhead==count(w)
 return b,overhead
def scan():
 import ctc21
 assert sha(pub22/'frozen.json')=='33230944fa5432e42257922f6b0ad9e5abdd90990b5225a0a9e97c48a02851f1'
 frame=[];maps=[];point=[]
 records={(r['cid'],r['label']):r for r in tab21('ctc')}
 for a in tab22('proof'):
  i=a['cid'];x,=[z for z in ctc21.points if z['cid']==i]
  lg=work22/'audit'/i.zfill(3)/'proof_0_Fuse22.log'
  assert sha(lg)==a['log']
  pic=pics(lg);n=len(pic);assert n==int(x['frames'])and [v['poc']for v in pic]==[p['poc']for p in pics(ctc21.origin(x)/'once_Current.log')]
  q={};aux={}
  for tag in ('Current','567','Split21'):
   f=ctc21.file0(x,tag);z=records[i,tag]
   assert sha(f)==z['stream']
   if tag=='Split21':assert z['stream']==a['stream']
   q[tag],aux[tag]=split(f.read_bytes(),n);assert sum(q[tag])+aux[tag]==int(z['bits'])
  c0=int(records[i,'Current']['bits'])
  meta={k:x[k]for k in 'cid cfg seq qp ip start'.split()};meta.update(n=n,second=pic[1]['picture'])
  maps.append(dict(**meta,signal=pic[1]['nal'],poc=pic[1]['poc'],firstQ=pic[0]['sliceQP'],secondQ=pic[1]['sliceQP'],ref=c0,**{'other'+k:v for k,v in aux.items()}))
  for k,info in enumerate(pic):frame.append(dict(**meta,rank=k+1,**info,**{t:w[k]for t,w in q.items()}))
  segments={'first':[0],'second':[1],'start2':[0,1],'rest':list(range(2,n)),'total':list(range(n)),'nonVCL':[]}
  for label,ind in segments.items():
   def cost(name):return sum(q[name][p]for p in ind)+(aux[name]if label in ('total','nonVCL')else 0)
   u,v,w=[cost(t)for t in ('Current','567','Split21')]
   point.append(dict(**meta,segment=label,ref=u,old=v,split=w,weight=100*u/c0,local567=100*(u-v)/u,local21=100*(u-w)/u,charge567=100*(u-v)/c0,charge21=100*(u-w)/c0,increment=100*(v-w)/c0))
 return frame,maps,point
def totals(point):
 res=[]
 for group in ('LBC','LBE','LB7','RAC','RA32','RA64'):
  subset=[v for v in point if v['cfg']==group[:2]and(v['seq']in ('FourPeople','Johnny','KristenAndSara')if group=='LBE'else v['seq']not in ('FourPeople','Johnny','KristenAndSara')if group=='LBC'else int(v['ip'])==int(group[2:])if group in ('RA32','RA64')else True)]
  for label,s in by(subset,lambda x:x['segment']).items():
   g=by(s,lambda y:y['seq']);assert all(len(v)==4 for v in g.values())
   avg=lambda k:mean(mean(float(t[k])for t in v)for v in g.values())
   rec=dict(scope=group,segment=label,points=len(s),clips=len(g),**{k:avg(k)for k in ('weight','local567','local21','charge567','charge21','increment')})
   res.append(rec)
   if group!='LBE' and label not in ('nonVCL','start2'):print(group,label,*[round(rec[k],4)for k in ('weight','local567','local21','charge21','increment')])
  p={r['segment']:r for r in res if r['scope']==group}
  for k in ('weight','charge567','charge21','increment'):assert abs(sum(p[n][k]for n in ['first','second','rest','nonVCL'])-p['total'][k])<1.e-9
 return res
def main(save=True):
 if save:
  sources=source();f,a,d=scan()
  for key,r in [('bvi_structure',sources),('ctc_structure',a),('ctc_frames',f),('ctc_segments',d)]:save22(key,r)
 else:d=tab22('ctc_segments')
 z=totals(d)
 if save:save22('ctc_contrib',z)
 else:assert tab22('ctc_contrib')==[{k:str(y)for k,y in v.items()}for v in z]
if __name__=='__main__':main()
