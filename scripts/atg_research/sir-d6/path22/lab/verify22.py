from twentytwo import *
import causal22,stats22,timer22,window22,native22,tailstats22,paired22,windowgap22,head22,mass22,time22
from collections import Counter
def check():
 x=pub22/'frozen.json';assert sha(x)=='33230944fa5432e42257922f6b0ad9e5abdd90990b5225a0a9e97c48a02851f1'
 aa=json.loads(x.read_text())['files']
 for src,d in aa.items():
  if src not in ('path22/work/Reuse22','path22/work/Fuse22'):assert sha(root/src)==d,src
 causal22.verify();stats22.life(False);timer22.summary(False);window22.summary(False);native22.summary(False)
 for k in ('causal','profile','layer'):
  for r in tab22(k):
   if r['label']in ['Reuse22','Fuse22']:assert r['app']==aa['path22/work/'+r['label']]
   if r['label']=='Probe0':assert int(r['diff'])==0
 tailstats22.stats(False);paired22.summary(False);windowgap22.main(False);head22.analyze(False)
 s=tab22('bvi_structure');assert len(s)==137
 ra=[v for v in s if v['cfg']=='RA']
 assert len(ra)==54 and all(q['second']=='CRA'and q['poc']=='32'and q['pic']=='I'for q in ra)
 assert len({r['seq']for r in s})==29
 frames=tab22('ctc_frames')
 assert len(frames)==1424
 flags=Counter((r['signal'],r['second'])for r in tab22('ctc_structure')if r['cfg']=='RA')
 assert flags=={('CRA','I'):4,('TRAIL','B'):12}
 bypoint=by(frames,lambda r:r['cid'])
 assert len(bypoint)==44
 index={(r['cid'],r['label']):r for r in tab21('ctc')}
 for a in tab22('ctc_structure'):
  cid=a['cid'];g=bypoint[cid]
  for k in ('Current','567','Split21'):
   assert int(index[cid,k]['bits'])==int(a['other'+k])+sum(int(q[k]) for q in g)
  for row in [q for q in tab22('ctc_segments')if q['cid']==cid]:
   j=row['segment'];start,stop={'first':(0,1),'second':(1,2),'start2':(0,2),'rest':(2,len(g)),'total':(0,len(g)),'nonVCL':(0,0)}[j]
   for k,t in [('Current','ref'),('567','old'),('Split21','split')]:
    assert int(row[t])==sum(int(q[k])for q in g[start:stop])+(int(a['other'+k])if j in ('total','nonVCL')else 0)
 for q in tab22('proof')+tab22('paired'):
  assert q['stream']==index[q['cid'],q['model']]['stream']and int(q['frames'])==int(q['checked'])
  assert q['app']==(aa['path22/work/'+q['label']]if q['label']in ('Reuse22','Fuse22')else index[q['cid'],q['label']]['decoder'])
 import slices22
 slices22.main(False);mass22.mass(False);time22.analyze(False)
 print('VERIFIED reports and cohort identities')
if __name__=='__main__':check()
