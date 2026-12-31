from eleven import *
def run():
 all0=[];units=[]
 role={int(v['id']):v['unit']for v in read(d5/'tables/targets.csv')}
 for part in ['train','select']:
  old={v['i']:v for v in tab10('verified_'+part)if v['label']=='Scale8'}
  for i,v in by(tab11('trace_'+part),lambda x:x['i']).items():
   r=co[i];assert r['part']==part and len(v)==98 and all(x['digest']==old[i]['digest']and x['cost']==old[i]['cost']for x in v)
   assert sum(int(x['n'])for x in v)==int(old[i]['n'])
   assert abs(sum(float(x['final'])for x in v)-float(old[i]['cost']))<.001
   def agg(vals):
    sums={k:100*sum(float(x[k])for x in vals)/int(r['bits'])for k in 'base start short bank edge path mix final'.split()}
    diff=lambda a,b:sums[a]-sums[b]
    return dict(i=i,part=part,seq=r['seq'],cfg=r['cfg'],qp=r['qp'],raw=sums['base'],fixed=diff('base','start'),hidden=diff('start','short'),online=diff('short','bank'),path=diff('bank','path'),edge=diff('path','mix'),joint=diff('edge','mix')-diff('bank','path'),mean=diff('mix','final'),total=diff('base','final'))
   for unit,z in by(v,lambda r:role.get(int(r['task']),'EP')).items():units.append(dict(unit=unit,**agg(z)))
   for phase,w in [('first',v[::2]),('later',v[1::2]),('all',v)]:all0.append(dict(phase=phase,**agg(w)))
 metrics='raw fixed hidden online path edge joint mean total'.split()
 sums=report(all0,metrics,['part','phase'])
 save11('attribution',sums);save11('attribution_points',all0);save11('attribution_units',report(units,metrics,['part','unit']))
 for r in sums:
  if r['part']=='select' or r['phase']=='all':print(r['part'],r['phase'],r['cfg'],*[round(r[j],4)for j in metrics])
if __name__=='__main__':run()
