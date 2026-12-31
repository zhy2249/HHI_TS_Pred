from runner import *
from collections import defaultdict
def statlog():
 recs=[];err=[]
 for d in sorted(out.glob('*/*')):
  if not(d/'plan.json').is_file()or d.name.startswith('AI'):continue
  u=load(d/'plan.json');log=(d/'enc.log').read_text(errors='replace')if(d/'enc.log').exists()else''
  fl=encframes(log);fin=(d/'ok.json').exists()
  if ((d/'failed.json').exists()and not fin)or 'Error at' in log or 'ERROR:'in log:err.append([d.parent.name,d.name,log[-160:]])
  recs.append(dict(name=u['seq'][0],mode=u['mode'],cfg=u['cfg'],q=u['qp'],n=len(fl),ok=int(fin),st=','.join(str(x['reported_ET']) for x in fl[-2:]),hashes=len(fl)if fin else 0))
 print(stamp(),'verified',24+sum(r['ok']for r in recs),'/72','recon',96+sum(r['hashes']for r in recs),'enc',96+sum(r['n']for r in recs),'/1656','errors',err)
 for c in ['LB','RA']:
  row=[]
  for t in titles:
   x=[r for r in recs if r['cfg']==c and r['name']==t[0]];v=[r for r in x if not r['ok']]
   row.append(t[0]+' '+str(sum(r['ok']for r in x))+'/12 '+' '.join(k['mode'][0]+str(k['q'])+'='+str(k['n'])+'('+k['st']+')'for k in v))
  print(c,' | '.join(row))
if __name__=='__main__':statlog()
