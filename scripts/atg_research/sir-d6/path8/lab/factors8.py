from eight import *
def metrics(write=True):
 q=tab8('fit8');a=tab8('spaces')
 assert len(q)==len({(r['id'],r['i'])for r in q})==18*25
 base={(r['id'],r['i']):r for r in tab8('union8')}
 extra={r['i']:r for r in tab8('pressure_sweep')if r['id']=='2'}
 for r in q:
  k=r['i'];i=int(r['id']);u=a[i];m=co[k]
  assert m['part']=='select'and r['bytes']==u['used']
  # Equal slot counts can encode different paths. Assert only when the packed selectors match.
  if i==1:
   assert (work8/'projections.bin').read_bytes()[1900:3800]!=(work8/'unified8.bin').read_bytes()[4*1900:5*1900]
  if i==11:assert r['digest']==extra[k]['digest']
  n=int(r['n']);r.update(seq=m['seq'],cfg=m['cfg'],qp=m['qp'],gain=100*float(r['delta'])/int(m['bits']),visits=int(r['states'])/n,ratio=int(r['contrast'])/n,joint=int(r['cycle'])/n,flips=100*int(r['changes'])/n)
 sums=report(q,['gain','visits','ratio','joint','flips'],['id','bytes'])
 y={(v['id'],v['cfg']):v for v in sums}
 for v in sums:
  i=int(v['id']);c=v['cfg'];g=[t['gain']for t in q if t['id']==v['id']and t['cfg']==c]
  v.update(win=sum(r>0 for r in g),lo=min(g),hi=max(g),cap=a[i]['cap'],span=a[i]['span'],items=a[i]['items'])
  v0=y[str(i//9*9+i%3),c];v1=y[str(i//9*9+i%3+3),c]
  v.update(extra=v['gain']-v0['gain'],mix=v['gain']-v1['gain'])
 for k,vs in by(sums,lambda v:int(v['id'])).items():
  print(k,vs[0]['bytes'],round(vs[0]['visits'],3),*[round(r[n],5)for r in vs for n in ['gain','win','extra']])
 if write:save8('fit_summary',sums)
 else:assert tab8('fit_summary')==[{k:str(v)for k,v in row.items()}for row in sums]
if __name__=='__main__':metrics()
