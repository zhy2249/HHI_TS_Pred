from ref import *
from concurrent.futures import ThreadPoolExecutor
import struct
D1=R.parent.parent.parent.parent/'atg-tq2/HHI_TS_pred/runs/atg_tq2_dq'
D1=P.home()/'.codex/visualizations/2026/12/14/01a2725b-d9d4-7a93-81f4-6a5368144968/atg-tq2/HHI_TS_pred/runs/atg_tq2_dq'
keys=[k for k,v in cat.items() if v['scope']=='hold' and v['qp'] in ['27','37']]
assert len(keys)==4
def args(k,app,target,wd=W):
  root,meta=area(k)
  c=cat[k];info=source(k);seq=wd/'cfg/per-sequence'/(c['title']+'.cfg');conf=wd/'cfg/encoder_lowdelay_nx2High.cfg'
  old=jsonfile(D1/'closed'/k.replace('_q27','_q37')/'plan.json')
  assert sha(seq)==old['seq'] and sha(conf)==old['cfg']
  return list(map(str,[app,'-c',conf,'-c',seq,'-i',info['TQ_RAW'],'-fs',c['start'],'-f',c['frames'],'-q',c['qp'],'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',target/'stream.bin','-o',target/'enc.yuv']))
def job(k):
  path=R/'price'/k;path.mkdir(exist_ok=True,parents=True)
  p,proof=area(k);app=R/'Capture'
  cmd=args(k,app,path)
  rec=dict(case=k,cmd=cmd,sha=sha(app),raw=jsonfile(E/'local'/k/'record.json')['raw'],baseline=sha(p/'input.bin'))
  state=path/'manifest.json'
  if state.exists():assert jsonfile(state)==rec
  else:state.write_text(json.dumps(rec,indent=1))
  if not (path/'stream.bin').exists():
    with (path/'enc.log').open('wb')as f:subprocess.run(cmd,cwd=path,check=True,stdout=f,stderr=subprocess.STDOUT)
  enc=(path/'enc.log').read_text(errors='replace')
  assert 'Total Time:'in enc and 'SignPred:4' in enc
  assert sha(path/'stream.bin')==rec['baseline'],k
  md=re.findall(r'\[MD5:([0-9a-f,]+)\]',enc)
  assert md==proof['md5'] and len(md)==3
  rec.update(recon=sha(path/'enc.yuv'),lambda_data=sha(path/'prices.csv'),winner=sha(path/'ctus.csv'),ok=True)
  (path/'receipt.json').write_text(json.dumps(rec,indent=1));print('match',k,flush=True)
if __name__=='__main__':
 for k in keys:print(k,source(k)['TQ_RAW'],cat[k]['frames'],cat[k]['bits'],flush=True)
 with ThreadPoolExecutor(4)as pool:list(pool.map(job,keys))
