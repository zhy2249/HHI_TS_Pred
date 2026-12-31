from ref import *
import time,struct,resource
from concurrent.futures import ThreadPoolExecutor,as_completed
from functools import lru_cache
orig=P3.parents[1]/'bin/release'
titles=['BasketballDrill','Johnny']
QPS=[22,27,32,37]
work=R/'round'
jobs=[(u,t,n) for n in QPS for u in ('LB','RA') for t in titles]
def key(job):
 u,t,n=job
 return f"{u}_{t}_s64_f{32 if u=='LB' else 33}_q{n}"
def cleanenv():
 return dict({k:v for k,v in os.environ.items() if not k.startswith(('TS_','DQ_','HHI_','ATG_','R13_'))},OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
@lru_cache(None)
def sequence(u,t):
 config=W/'cfg'/('encoder_lowdelay_nx2High.cfg'if u=='LB'else'encoder_randomaccess_nx2High.cfg')
 seq=W/'cfg/per-sequence'/(t+'.cfg')
 def get(name):return re.search(r'^'+name+r'\s*:\s*(\S+)',seq.read_text(),re.M)[1]
 v,=list((home/'videos').glob('class*/'+get('InputFile')))
 n=32 if u=='LB'else 33;w=int(get('SourceWidth'));h=int(get('SourceHeight'));size=w*h*3//2
 assert get('InputBitDepth')=='8' and get('InputChromaFormat')=='420'
 with open(v,'rb')as f:
    f.seek(size*64);raw=f.read(size*n)
 assert len(raw)==size*n
 return dict(preset=u+'_HIGH',cfg=str(config),configHash=sha(config),seq=str(seq),seqHash=sha(seq),title=t,w=w,h=h,start=64,n=n,fps=int(get('FrameRate')),input=str(v),raw=hashlib.sha256(raw).hexdigest())
def buildargs(app,info,qp):
 return list(map(str,[app,'-c',info['cfg'],'-c',info['seq'],'-i',info['input'],'-fs',info['start'],'-f',info['n'],'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b','stream.bin','-o','rec.yuv']))
def jobrun(job,side,app,core,dest=work):
 k=key(job);u,t,n=job
 path=dest/side/k;path.mkdir(parents=True,exist_ok=True)
 info=sequence(u,t)
 args=buildargs(app,info,n)
 manifest=dict(case=k,side=side,qp=n,core=core,app=sha(app),cmd=args,**info)
 plan=path/'plan.json'
 if plan.exists():assert manifest==jsonfile(plan)
 else:plan.write_text(json.dumps(manifest,indent=1))
 if (path/'done.json').exists():
    check=jsonfile(path/'done.json')
    assert check['hash']==sha(path/'stream.bin')and check['rec']==sha(path/'rec.yuv')
    return k
 assert not(path/'enc.log').exists(),k
 start=time.time()
 print('start',side,k,core,time.asctime(),flush=True)
 with open(path/'enc.log','wb')as f:
    cmd=['taskset','-c',str(core),*args]
    proc=subprocess.Popen(cmd,cwd=path,stdout=f,stderr=subprocess.STDOUT,env=cleanenv())
    (path/'run.json').write_text(json.dumps(dict(pid=proc.pid,started=start,core=core)))
    pid,status,ru=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
    assert proc.returncode==0,(side,k,status)
 out=(path/'enc.log').read_text(errors='replace')
 assert 'Total Time:'in out and 'SignPred:4'in out and 'TS_FIXED_PREDICTOR=current' in out
 checks=re.findall(r'\[MD5:([0-9a-f,]+)\]',out)
 assert len(checks)==info['n']and(path/'rec.yuv').stat().st_size==info['w']*info['h']*3*info['n']
 h=sha(path/'stream.bin');a=dict(start=start,end=time.time(),cpu=float(re.search(r'Total Time:\s*([\d.]+) sec',out)[1]),user=ru.ru_utime,sys=ru.ru_stime,peak=ru.ru_maxrss,md5=checks,hash=h,rec=sha(path/'rec.yuv'),log=sha(path/'enc.log'))
 if u=='LB'and side=='Current':
    a['history_match']=cat[k]['sha256']==h
 (path/'done.json').write_text(json.dumps(a,indent=2));print('finish',side,k,core,round(a['cpu'],2),flush=True)
 return k
if __name__=='__main__':
 assert sha(orig/'EncoderApp')=='9722bfadc20fd14973265d9fd69b35f84c322fffe55dec3082e2a78835b4e93c'
 # Fixed processor assignment for the comparison. Four shorter anchors share queues.
 cores=[0,2,4,6,8,10,1,3,5,7,9,11]
 def lane(i):
    for j in [i]+([i+4]if i>=8 else []):jobrun(jobs[j],'Current',orig/'EncoderApp',cores[i])
 with ThreadPoolExecutor(12)as pool:
    for t in as_completed([pool.submit(lane,i)for i in range(12)]):t.result()
