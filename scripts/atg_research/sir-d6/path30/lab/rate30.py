from thirty import *
def detail(save=True):
 if save:
  import ctc30 as kit
  from slices22 import split,pics
  out=[]
  index={(v['cid'],v['label']):v for v in tab30('ctc')}
  old=by(tab28('frames'),lambda r:r['cid'])
  for x in kit.points:
   i=x['cid'];m=old[i];n=int(x['frames']);assert len(m)==n
   q={name:[int(z[name])for z in m]for name in ['Current','Joint27','Lite28']}
   for tag in ['567','Lean29',*kit.frozen]:
    v=index[i,tag];f=kit.file0(x,tag)
    assert sha(f)==v['stream']
    check=pics(kit.data_dir(x,tag)/('once_'+tag+'.log'));assert len(check)==n
    assert all((p['poc'],p['tid'],p['picture'])==(int(z['poc']),int(z['tid']),z['picture'])for p,z in zip(check,m))
    q[tag],over=split(f.read_bytes(),n);assert sum(q[tag])+over==int(v['bits'])
   for k,v in enumerate(m):out.append(dict(**{p:v[p]for p in ['cid','seq','cfg','start','ip','qp','poc','tid','picture','rank']},**{t:y[k]for t,y in q.items()}))
  save30('frames',out)
 bycid=by(tab30('frames'),lambda r:r['cid'])
 index={(v['cid'],v['label']):v for v in tab30('ctc')};a=[]
 for i,z in bycid.items():
  ref=index[i,'Current'];assert int(ref['frames'])==len(z)
  for name in ['567','Joint27','Lite28','Lean29','Slim30','Byte30','Open30']:
   q=index[i,name];base=int(ref['bits']);l=index[i,'Lean29']
   v=lambda name,rows:sum(int(r[name])for r in rows)
   def add(tag,seg):
    den=v('Current',seg);bits=v(name,seg)
    a.append(dict(cid=i,label=name,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],segment=tag,frames=len(seg),raw=den,new=bits,pct=100*den/base,local=100*(den-bits)/max(den,1),gain=100*(den-bits)/base,vsLean=100*(v('Lean29',seg)-bits)/base,vs27=100*(v('Joint27',seg)-bits)/base))
   add('first',z[:1]);add('second',z[1:2]);add('start2',z[:2]);add('rest',z[2:])
   add('intra',[r for r in z if r['picture']=='I']);add('inter',[r for r in z if r['picture']!='I'])
   add('allVCL',z)
   assert abs((a[-2]['gain']+a[-3]['gain'])-a[-1]['gain'])<1.e-9
   gain=100*(int(l['bits'])-int(q['bits']))/base
   if name in ['Slim30','Byte30','Open30']:assert abs(a[-1]['vsLean']-gain)<1.e-9
 summary=report(a,['pct','local','gain','vsLean','vs27'],['label','segment'])
 for key,z in [('frame_points',a),('frame_summary',summary)]:
  if save:save30(key,z)
  else:assert tab30(key)==[{k:str(v)for k,v in r.items()}for r in z]
 for z in summary:
  if z['label']=='Slim30':print(z['cfg'],z['segment'],*[round(z[k],5)for k in ('pct','local','gain','vsLean','vs27')])
if __name__=='__main__':detail()
