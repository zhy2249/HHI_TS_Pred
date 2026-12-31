from pathlib import Path as P
import os,sys,json,subprocess,re,struct,math,csv,time,hashlib,shutil,itertools,statistics as st,concurrent.futures as cf
R=P(__file__).resolve().parent
W=R.parents[1];B=W.parents[1]
L=B/'e10-light/HHI_TS_pred/runs/e10_light';A=B/'e10-additive/HHI_TS_pred/runs/e10_add'
T=P.home()/'.codex/worktrees'
Z=T/'atg-e10/HHI_TS_pred/runs/atg_e10_20261217'
E=T/'atg-e11/HHI_TS_pred/runs/atg_e11_20261218'
TS=T/'ts-r85/HHI_TS_pred/runs/ts_r85/points'
Q=B/'atg-dq8-closed/HHI_TS_pred/runs/atg_dq8_closed'
baseline=B/'atg-tq3/HHI_TS_pred/bin/release'
attach=P('/home/zhy/.codex/attachments/a227e815-56dd-487f-93a3-e8a598435b6c')
sys.path.insert(0,str(W/'scripts'))
def sha(x):
 h=hashlib.sha256()
 with P(x).open('rb')as f:
    for b in iter(lambda:f.read(2**21),b''):h.update(b)
 return h.hexdigest()
def load(x):return json.loads(P(x).read_text())
def put(path,data):
 p=P(path);p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix(p.suffix+'.tmp')
 with tmp.open('w')as f:f.write(data if isinstance(data,str)else json.dumps(data,ensure_ascii=False,indent=1));f.flush();os.fsync(f.fileno())
 tmp.replace(p)
def rows(f):return list(csv.DictReader(P(f).read_text(encoding='utf-8-sig').splitlines()))
def save(path,records):
 import io
 a=io.StringIO();w=csv.DictWriter(a,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records);put(path,a.getvalue())
def env():return dict(HOME=str(P.home()),PATH='/usr/bin:/bin',LANG='C',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
qps=[22,27,32,37]
def fresh(task):
 t,ss,q=task; key=f'RA_{t}_s{ss}_n33_q{q}'
 d=R/'anchors'/key;d.mkdir(parents=True,exist_ok=True)
 if (d/'done.json').exists():
    a=load(d/'done.json');assert a['hash']==sha(d/'stream.bin')
    return
 assert sha(baseline/'EncoderApp')==load(Q/'frozen.json')['originalEncoder']
 v=P.home()/'videos/classE'/(t+'_1280x720_60.yuv')
 cfg=W/'cfg/encoder_randomaccess_nx2High.cfg';seq=W/'cfg/per-sequence'/(t+'.cfg')
 args=list(map(str,[baseline/'EncoderApp','-c',cfg,'-c',seq,'--IntraPeriod='+str(32 if ss==64 else 64),'-i',v,'-q',q,'-f',33,'--FrameSkip='+str(ss),'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o','rec.yuv','-b','stream.bin']))
 put(d/'plan.json',dict(key=key,cmd=args,encoder=sha(baseline/'EncoderApp'),cfg=sha(cfg),seq=sha(seq)))
 print(time.asctime(),'BEGIN',key,flush=True)
 with open(d/'encode.log','wb')as f:subprocess.run(args,env=env(),stdout=f,stderr=subprocess.STDOUT,cwd=d,check=True)
 txt=(d/'encode.log').read_text();assert txt.count('[MD5:')==33 and 'Total Time:'in txt and 'SignPred:4'in txt
 assert (d/'rec.yuv').stat().st_size==33*1280*720*3
 put(d/'done.json',dict(hash=sha(d/'stream.bin'),rec=sha(d/'rec.yuv'),log=sha(d/'encode.log')))
 print(time.asctime(),'DONE',key,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6)as pool:
    list(pool.map(fresh,[('Johnny',352,q)for q in qps]+[('FourPeople',320,q)for q in (27,37)]))
