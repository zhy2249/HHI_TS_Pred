"""Interleaved decoder time after the validation runs, one logical CPU, no output or hash overhead."""
from results import *
from itertools import permutations
from datetime import datetime
from statistics import median
def bench(ok,c,t,q,it,order,m):
 source=out/m/f'{c}_{t}_q{q}';z=ok[m,c,t,q]
 app=exe(m,'Decoder');core=4
 trial=root/'bench'/f'{c}_{t}_q{q}'/f'{it}_{m}';trial.mkdir(exist_ok=True,parents=True)
 cmd=[str(app),'-b',str(source/'stream.bin'),'--SEIDecodedPictureHash=0']
 plan=dict(app=z['dec_sha'],stream=z['stream'],cmd=cmd,core=core)
 if (trial/'plan.json').is_file():assert load(trial/'plan.json')==plan
 else:put(trial/'plan.json',plan)
 if (trial/'done.json').is_file():return load(trial/'done.json')
 v=run(cmd,core,trial,'dec.log');log=(trial/'dec.log').read_text(errors='replace')
 assert len(re.findall(r'^POC\s',log,re.M))==z['n'] and 'Total Time:' in log
 if m!='Current':assert f'TQ18-{m} SPS read'in log
 result=dict(mode=m,cfg=c,seq=t,qp=q,frames=z['n'],it=it,order=order,core=core,reported=float(re.search(r'Total Time:\s*([\d.]+)',log)[1]),**v)
 put(trial/'done.json',result)
 return result
def series(ok,cs=cfgs):
 raw=[];timing=[]
 for c in cs:
  for j,t in enumerate(titles):
   for k,q in enumerate(Q):
    vals=[];order=list(permutations(modes));rot=(j*4+k)%6;order=order[rot:]+order[:rot]
    for it,launch in enumerate([tuple(modes)]+order):
     for index,m in enumerate(launch):
      r=bench(ok,c,t,q,it,index,m);raw.append(r)
      if it:vals.append(r)
    for ref,m in [('Current','B0'),('Current','D0'),('B0','D0')]:
     def values(m,prop):return [v[prop]for v in vals if v['mode']==m]
     mi=values(m,'cpu');ri=values(ref,'cpu')
     ratios=[100*b/a for a,b in zip(ri,mi)];e=ok[m,c,t,q];r=ok[ref,c,t,q]
     timing.append(dict(cfg=c,seq=t,qp=q,ref=ref,mode=m,cpu_median=median(mi),ref_cpu_median=median(ri),dec_pct=median(mi)/median(ri)*100,
      pairedMedian=median(ratios),pairedMin=min(ratios),pairedMax=max(ratios),pairedMAD=median(abs(v-median(ratios))for v in ratios),
      application_pct=100*median(values(m,'reported'))/median(values(ref,'reported')),enc_s=e['cpu'],ref_enc_s=r['cpu'],enc_pct=100*e['cpu']/r['cpu']))
    print(stamp(),'timed',c,t,q,*[round(z['dec_pct'],3)for z in timing[-3:]],flush=True)
    write(tab/'rounds.csv',raw);write(tab/'times.csv',timing)
 ag=[]
 for c in cs+['overall']:
  for t in titles+['avg']:
   for ref,m in [('Current','B0'),('Current','D0'),('B0','D0')]:
    z=[r for r in timing if r['ref']==ref and r['mode']==m and (c=='overall'or r['cfg']==c)and(t=='avg'or r['seq']==t)]
    if not z:continue
    mean=lambda key:stat.mean(u[key]for u in z)
    row=dict(cfg=c,seq=t,ref=ref,mode=m,n=len(z),enc_pct=mean('enc_pct'),enc_total=mean('enc_s')/mean('ref_enc_s')*100,
       dec_pct=mean('dec_pct'),dec_total=mean('cpu_median')/mean('ref_cpu_median')*100,dec_max=max(u['dec_pct']for u in z),eventMAD=mean('pairedMAD'))
    ag.append(row)
    if t=='avg':print('time',row,flush=True)
 write(tab/'timing.csv',ag)
if __name__=='__main__':
 ok=report(strict=True)
 series(ok)
