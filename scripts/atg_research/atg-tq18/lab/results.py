from runner import *
sys.path.insert(0,str(root/'ledger'))
sys.path.insert(0,str(root.parent/'atg-tq7/HHI_TS_pred/scripts'))
import ts_results_ledger as led
from ts_fixed_analyze import bd_rate
modes=['Current','B0','D0'];cfgs=['AI','LB','RA'];tab=root/'tables'
def patchstats(log,m):
 if m=='Current':return 0,0,0
 a=re.findall(r'^TQ18-'+m+r' hidden=(\d+) changed=(\d+) check=([0-9a-f]+)',log,re.M)
 return tuple(sum(int(t[j],16 if j==2 else 10)for t in a)for j in range(3))
def certify(d):
 z=load(d/'ok.json');p=load(d/'plan.json')
 for lab,fn in [('stream','stream.bin'),('log','enc.log'),('decoded','dec.log'),('plan','plan.json'),('points','frames.csv')]:assert sha(d/fn)==z[lab],(d,lab)
 for a,k in [('enc','Encoder'),('dec','Decoder')]:assert sha(exe(z['mode'],k))==p[a],d
 s=(d/'enc.log').read_text(errors='replace');e=(d/'dec.log').read_text(errors='replace')
 t=encframes(s);n=p['n'];m=z['mode'];cfg=z['cfg']
 assert z['md5']==n==len(t) and sorted(k['poc']for k in t)==list(range(n))
 assert all(u in s for u in ['SignPred:4','DQ:1','TS_FIXED_PREDICTOR=current','Total Time:'])
 assert all(u in e for u in ['Total Time:', 'TS_FIXED_PREDICTOR=current'])
 assert z['bits']==sum(g['bits']for g in t)==count((d/'stream.bin').read_bytes())
 assert z['bytes']==(d/'stream.bin').stat().st_size
 matches=re.findall(r'^POC\s*(\d+) .*?\[MD5:([\w,]+),\(OK\)\]',e,re.M)
 assert len(matches)==n and {int(j):k for j,k in matches}=={h['poc']:h['md5']for h in t}
 summary=re.findall(r'^\s*(\d+)\s+a\s+([.\d]+)\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+([a-f0-9]{16})\s+([a-f0-9]{16})\s+([a-f0-9]{16})',s,re.M)
 assert len(summary)==1,(d,summary)
 v=summary[0];assert int(v[0])==n and abs(float(v[1])-z['kbps'])<.00006,(d,v[1],z['kbps'])
 for key,ps in zip('yuv',v[2:]):assert abs(conv(ps)-z[key])<1e-9
 if cfg=='RA':assert t[1]['poc']==32 and t[1]['nal']=='CRA'
 ns,changed,check=patchstats(e,m)
 if m!='Current':
  marker={'B0':'b181','D0':'b182'}[m];assert f'TQ18-{m} SPS write {marker}' in s and f'TQ18-{m} SPS read {marker}'in e
  assert patchstats(s,m)==(ns,changed,check),(d,patchstats(s,m),patchstats(e,m))
  assert ns>0 and (changed>0)==(m=='D0'),(d,ns,changed)
 return {**z,'start':p['start'],'ts':p['ts'],'core':p['core'],'cfg_sha':p['config'],'seq_sha':p['sc'],'raw':p['video'],'enc_sha':p['enc'],'dec_sha':p['dec'],'hidden':ns,'newBasis':changed,'tag':check,'headerCount':s.count('SPS write'),'Ibits':sum(g['bits']for g in t if g['frame']=='I'),'Idelta':t[0]['bits'],'trial':d.name,'check':'pass'}
def measure(v):return dict(rate_kbps=v['kbps'],psnr_y_db=v['y'],psnr_u_db=v['u'],psnr_v_db=v['v'])
def pair(c,t,q,m,b,u,v):
 assert [u[k]for k in ['start','ts','cfg_sha','seq_sha','raw','n']]==[v[k]for k in ['start','ts','cfg_sha','seq_sha','raw','n']]
 p=dict(cfg=c,seq=t,qp=q,method=m,ref=b,status='measured',anchor_record_status='pass',test_record_status='pass',
   **{'anchor_'+k:x for k,x in measure(u).items()},**{'test_'+k:x for k,x in measure(v).items()},test_bits=v['bits'],anchor_bits=u['bits'],
   enc_ratio=100*v['cpu']/u['cpu'],app_ratio=100*v['app']/u['app'],bit_diff=100*(v['bits']/u['bits']-1),md5=v['md5'],hidden=v['hidden'],newBasis=v['newBasis'])
 return p
def report(strict=False,save=True):
 led.self_test()
 ok={};caseframes=[]
 for d in sorted(out.glob('*/*')):
  if not (d/'ok.json').is_file()or d.parent.name not in modes:continue
  p=certify(d);k=p['mode'],p['cfg'],p['seq'],p['qp'];assert k not in ok;ok[k]=p
  for fr in read(d/'frames.csv'):
   caseframes.append(dict(mode=k[0],cfg=k[1],seq=k[2],qp0=k[3],**fr))
 if strict:assert len(ok)==72,len(ok)
 pairs=[];curves=[];slices=[];ratios=[]
 for c in cfgs:
  for b,m in [('Current','B0'),('Current','D0'),('B0','D0')]:
   both=[]
   for t in titles:
    r=[]
    for q in Q:
     a=ok.get((b,c,t,q));z=ok.get((m,c,t,q))
     if not a or not z:continue
     r.append(pair(c,t,q,m,b,a,z))
    pairs+=r
    if len(r)==4:
     y=led.sequence_result(r);assert y['status']=='complete',y
     row=dict(cfg=c,ref=b,mode=m,seq=t,**y,enc_pct=stat.mean(p['enc_ratio']for p in r),
       cpu_sum_pct=100*sum(ok[m,c,t,q]['cpu']for q in Q)/sum(ok[b,c,t,q]['cpu']for q in Q))
     curves.append(row);both.append(row)
     for q in Q:slices.append(dict(cfg=c,ref=b,mode=m,seq=t,**led.qp_result(r,q)))
   if len(both)==2:
    ratios.append(dict(cfg=c,ref=b,mode=m,**{k:stat.mean(u[k]for u in both)for k in [*led.BD,'enc_pct']},
      cpu_sum_pct=100*sum(ok[m,c,t,q]['cpu']for q in Q for t in titles)/sum(ok[b,c,t,q]['cpu']for q in Q for t in titles)))
 if save:
  for name,z in [('points',list(ok.values())),('frames',caseframes),('pairs',pairs),('curves',curves),('qp',slices),('mean',ratios)]:
   if z:write(tab/(name+'.csv'),z)
 print(stamp(),len(ok),'points',len(caseframes),'verified frames',len(curves),'curves')
 for z in ratios:print(z['cfg'],z['mode'],z['ref'],*[round(z[x],4)for x in [*led.BD,'enc_pct','cpu_sum_pct']])
 return ok
if __name__=='__main__':report('strict'in sys.argv)
