import os,re,subprocess,hashlib,json,sys,time,csv,resource,statistics,concurrent.futures,collections
from pathlib import Path as P
import hub
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
R=P.cwd();out=R/'cert'
root=hub.R; x102=root.parents[3]/'atg-e102/HHI_TS_pred/runs/atg_e102_20261218'
du=hub.M;dw=x102.parents[1]/'docs/experiments/results/atg_e102_20261218/Core'
sources={k:(sc,n,p)for sc,k,n,p in hub.sources()}
testcases=[k for k,(s,n,p) in sources.items() if s in hub.PRIMARY]
dev=[k for k,(s,n,p) in sources.items() if s in hub.DEV]
previous=R.parents[3]/'e10-light/HHI_TS_pred/runs/e10_light'
desc=json.loads(P('variant.json').read_text())
ds=R/desc['ds']; plan=desc['plan']
methods={'cur':('Current',previous/'V1/CE32/points.csv',None),
'g1':('bal',previous/'V1/CE32/points.csv',previous/'V1/streams/bal'),
'g2':('W1',dw/'primary_points.csv',x102/'W1/streams/slow'),
'old3':('deep',du/'Study/U3_points.csv',root/'U3/streams/deep'),
'g3':(plan,ds/'CE32/points.csv',ds/'streams'/plan)}
ind={m:{v['case']:v for v in hub.rows(f)if v['scope']=='CE32' and v['name']==label}for m,(label,f,p)in methods.items()}
def stream(m,k):
 p=methods[m][2];return (p/k/'stream.bin')if p else sources[k][2]/'input.bin'
ids=dict(g1='A201',g2='5D01',g3='%04X'%desc['id'],old3='6D01')
def bd():
 t={}; recs=[];qs=[];groups={};pts=[]
 for m,by in ind.items():
  assert sorted(by)==sorted(testcases),(m,len(by))
  for k,v in by.items():
   g=ind['cur'][k];z=stream(m,k)
   for col in ('title','frames','start','qp','psnr_y_db','psnr_u_db','psnr_v_db'):
    assert v[col]==g[col],(m,k,col)
   assert v['sha256']==hub.sha(z) and hub.count(z.read_bytes())==int(v['bits']),(m,k,z)
   assert v['current_bits']==g['bits'] and sources[k][1]==32
   assert abs(float(v['rate_kbps'])-float(g['rate_kbps'])*int(v['bits'])/int(g['bits']))<1e-5
   rec=dict(v,name=m);t[v['title'],m,int(v['qp'])]=rec;groups[v['title']]=v['category']
   pts.append({k:rec[k]for k in ('scope','case','name','category','title','start','frames','qp','bits','current_bits','file_bits','rate_kbps','current_rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','current_psnr_y_db','current_psnr_u_db','current_psnr_v_db','sha256')})
 for ref,m in [('cur',q)for q in methods if q!='cur']+[('old3','g3'),('g2','g3')]:
  row=[]
  for title in sorted(groups):
   v=hub.curve(t,title,ref,m);assert v['gap']<1.e-8;v['category']=groups[title];row.append(v);recs.append(v)
   for qp in (22,27,32,37):qs.append(dict(hub.curve(t,title,ref,m,qp),replaced=qp))
  print(ref,m,[round(statistics.mean(x['bd_611_pct']for x in row if x['category']in cat),6)for cat in ('C','E','CE')],sum(x['bd_611_pct']<0 for x in row))
 for fname,dd in [('points',pts),('curves',recs),('qp',qs)]:hub.dump(out/(fname+'.csv'),dd)
def app(m):return hub.REF/'DecoderApp'if m=='cur'else R/('release' if m=='g3' else m)/'bin/release/DecoderApp'
def check(pair):
 m,k=pair;p,n,ref=sources[k];blob=stream(m,k);exe=app(m)
 f=out/m/k;f.mkdir(exist_ok=True,parents=True)
 ready=json.loads((ref/'ready.json').read_text());sfile=f/'receipt.json'
 if sfile.exists():
  prev=json.loads(sfile.read_text())
  if prev['exe']==hub.sha(exe) and prev['stream']==hub.sha(blob):return prev
 with (f/'log').open('wb')as o:
  sub=subprocess.run([exe,'-b',blob,'-o','decoded.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],stdout=o,stderr=o,cwd=f)
 txt=(f/'log').read_text(errors='replace')
 assert sub.returncode==0,(m,k,txt[-370:])
 md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',txt)
 assert md==ready['md5'] and len(md)==n,(m,k,len(md),txt[-145:])
 if m in ids:assert 'identity=0x'+ids[m] in txt,(m,k,txt[:166])
 actual=hub.sha(f/'decoded.yuv')
 assert actual==checks[k],(m,k,actual,checks[k])
 (f/'decoded.yuv').unlink()
 rec=dict(method=m,case=k,frames=n,md5=len(md),samples=actual,stream=hub.sha(blob),exe=hub.sha(exe))
 sfile.write_text(json.dumps(rec));print('ok',m,k,flush=True);return rec
checks={q['case']:q['samples']for q in hub.rows(root/'U3/decoded.csv')if q['method']=='Current'}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='bd':bd()
 else:
  keys={'smoke':['LB_FourPeople_s96_f32_q37','LB_RaceHorsesC_s32_f32_q22'],'ce':testcases,'native':dev}[mode]
  with concurrent.futures.ThreadPoolExecutor(3)as pool:
   items=list(pool.map(check,[(m,k)for k in keys for m in sys.argv[2:]]))
  hub.dump(out/(mode+'_'+'_'.join(sys.argv[2:])+'.csv'),items)
