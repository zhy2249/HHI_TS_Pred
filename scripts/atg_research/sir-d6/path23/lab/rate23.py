from twentythree import *
def detail(save=True):
 if save:
  import ctc23 as kit
  from slices22 import split,pics
  out=[]
  index={(v['cid'],v['label']):v for v in tab23('ctc')}
  old=by(tab22('ctc_frames'),lambda r:r['cid'])
  for x in kit.points:
   i=x['cid'];m=old[i];n=int(x['frames']);assert len(m)==n
   q={'Current':[int(z['Current'])for z in m],'Split21':[int(z['Split21'])for z in m]}
   for tag in kit.frozen:
    v=index[i,tag];f=kit.file0(x,tag)
    assert sha(f)==v['stream']
    check=pics(kit.folder(x)/('once_'+tag+'.log'));assert len(check)==n
    assert all((p['poc'],p['tid'],p['picture'])==(int(z['poc']),int(z['tid']),z['picture'])for p,z in zip(check,m))
    q[tag],over=split(f.read_bytes(),n);assert sum(q[tag])+over==int(v['bits'])
   for k,v in enumerate(m):
    out.append(dict(**{p:v[p] for p in ['cid','seq','cfg','start','ip','qp','poc','tid','picture','rank']},**{t:y[k]for t,y in q.items()}))
  save23('frames',out)
 bycid=by(tab23('frames'),lambda r:r['cid'])
 index={(v['cid'],v['label']):v for v in tab23('ctc')}
 a=[]
 for i,z in bycid.items():
  ref=index[i,'Current'];assert int(ref['frames'])==len(z)
  for name in ['Pulse23','Trim23','Small23','Mini23']:
   q=index[i,name]
   b=index[i,'Split21']
   diff=lambda rows:100*sum(int(v['Split21'])-int(v[name])for v in rows)/int(ref['bits'])
   x=100*(int(b['bits'])-int(q['bits']))/int(ref['bits'])
   c=diff(z[:2]);d=diff(z[2:]);y=diff([v for v in z if v['picture']=='I'])
   a.append(dict(cid=i,label=name,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],first=diff(z[:1]),second=diff(z[1:2]),start2=c,later=d,intra=y,other=c+d-y,headers=x-c-d,file=x,total=100*(1-int(q['bits'])/int(ref['bits']))))
 summary=report(a,['first','second','start2','later','intra','other','headers','file','total'],['label'])
 for key,z in [('frame_points',a),('frame_summary',summary)]:
  if save:save23(key,z)
  else:assert tab23(key)==[{k:str(v)for k,v in r.items()}for r in z]
 for q in summary:print(q['label'],q['cfg'],*[round(q[k],5)for k in ('start2','later','intra','other','file')])
if __name__=='__main__':detail()
