"""Boundary, rollback, user input and per-sample reconstruction checks for the short smoke set."""
from pathlib import Path
import subprocess,re,json,os,sys,resource
from point83 import run
from rd import dump,summary,decode,count,sha
from validate import signal
def verify(root,on,off,out):
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 name='lowdelay_BasketballPass_s96_f2_q37'
 master=root/'Dfix'/name
 pilot=root/'smoke-alone'
 pilot.mkdir(exist_ok=True)
 def attempt(label,exe,args,val,key):
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_','GEOM_'))}
    env.update(val)
    p=subprocess.run([str(exe),*map(str,args)],capture_output=True,env=env)
    log=p.stdout+p.stderr
    (pilot/(label+'.log')).write_bytes(log)
    if p.returncode==0 or key not in log.decode(errors='replace'): raise RuntimeError((label,p.returncode,log[-300:]))
    print(label,p.returncode,flush=True)
 for k,v in [('invalid','3'),('malformed','1x')]:
    attempt(k,on/'EncoderApp',['--help'],{'HHI_ATG_E83':v},'Invalid, conflicting')
 attempt('mixed',on/'EncoderApp',['--help'],{'HHI_ATG_E83':'1','HHI_ATG_E81':'3'},'Invalid, conflicting')
 attempt('off-request',off/'EncoderApp',['--help'],{'HHI_ATG_E83':'2'},'Invalid, conflicting')
 bad=pilot/'unknown.bin';bad.write_bytes(signal((master/'v0/stream.bin').read_bytes(),0xe83f))
 attempt('unknown',on/'DecoderApp',['-b',bad],{},'unknown ATG path model')
 attempt('off-bitstream',off/'DecoderApp',['-b',master/'v5/stream.bin'],{},'experimental SPS flag 7')
 rows=[]
 for mode in (0,1,3,5,6):
    d=master/f'v{mode}'; path=d/'stream.bin';b=path.read_bytes()
    job=json.loads((d/'run.json').read_text())['job']
    marks,ps,sec=summary(d/'encode.log',2,b,50)
    rec=sha((d/'rec.yuv').read_bytes())
    if not mode:original=rec
    assert rec==original
    for alt in ['s2','scalar']:
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_'))}
        env['HHI_ATG_E82']='0' if alt=='scalar' else '1'
        data=pilot/'output.yuv'
        z=subprocess.run([str(on/'DecoderApp'),'-b',str(path),'-o',str(data)],env=env,capture_output=True,check=True)
        assert z.stdout.count(b'(OK)')==2 and sha(data.read_bytes())==rec
    rows.append(dict(set='smoke',sequence='BasketballPass',start=96,frames=2,qp=37,mode=mode,bits=count(b),
         kbps=count(b)*.025,y=ps[0],u=ps[1],v=ps[2],stream=sha(b),rec=rec,exe=job['sha'],source=str(d.relative_to(root)),checks='S2+scalar'))
 dump(out/'smoke.csv',rows)
 for prefix,app,m in [('off',off,0),('full',on,5)]:
    run(pilot/prefix,app/'EncoderApp','BasketballPass',96,2,37,m,default=True)
    p=pilot/prefix/name/f'v{m}'
    assert (p/'stream.bin').read_bytes()==(master/f'v{m}/stream.bin').read_bytes()
    assert sha((p/'rec.yuv').read_bytes())==original
    z=subprocess.run([str(app/'DecoderApp'),'-b',str(p/'stream.bin')],capture_output=True,check=True)
    assert z.stdout.count(b'(OK)')==2
    print(prefix,'default verified',flush=True)
if __name__=='__main__':verify(*map(Path,sys.argv[1:5]))
