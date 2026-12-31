from light7 import *
from native7 import *
import native7
from small7 import small
import os,traceback
native7.methods['C2']=L2
def clean(k):
 d=H/k/'C2';d.mkdir(parents=True,exist_ok=True)
 m=feedback4.info(k);e=encpath('C2','Encoder');dec=encpath('C2','Decoder')
 inp=m['stream'];ref=load(wdir(k,0)/'meta.json')
 assert sha(inp)==ref['stream']and ref['bits']==old.count(inp.read_bytes())
 commands=oracle7.cmd(k,e,L2);meta=dict(cmd=commands,sha=sha(e),dec=sha(dec),cfg=sha(commands[2]),seq=sha(commands[4]))
 refpic=d/'base.yuv'
 if not refpic.exists()or sha(refpic)!=ref['rec']:
    codec.decoded(encpath('ref','Decoder'),inp,d,m['hashes'],'decode0',refpic)
 assert sha(refpic)==ref['rec']
 flag=d/'done.json';bit=d/'loop.bin';pic=d/'dec.yuv';res=d/'enc.yuv'
 if flag.exists():
    r=load(flag);assert r['stream']==sha(bit)and r['recon']==sha(pic)==sha(res)and load(d/'plan.json')==meta;return r
 save(d/'plan.json',meta);print(time.ctime(),k,'start',flush=True)
 with (d/'enc.log').open('wb')as fp:
    subprocess.run(commands,cwd=d,env=old.env(),stdout=fp,stderr=fp,check=True)
 t=(d/'enc.log').read_text();md=re.findall(r'\[MD5:([a-f0-9,]+)\]',t);assert len(md)==3
 tx=codec.decoded(dec,bit,d,md,'decode',pic)
 assert all('TQ7-C2=0xD7A2'in text and 'Total Time:'in text for text in (t,tx))
 assert sha(res)==sha(pic)
 r=dict(key=k,mode='C2',n=3,qp=m['qp'],bits=old.count(bit.read_bytes()),md5=len(md),recon=sha(pic),stream=sha(bit),enc=sha(e),dec=sha(dec),cpu=float(re.search(r'Total Time:\s+([.0-9]+)',t)[1]))
 for y in d.iterdir():
    if y.is_file():
        with y.open('rb')as fp:os.fsync(fp.fileno())
 save(flag,r);print(time.ctime(),k,'pass',r['bits'],r['cpu'],flush=True)
 return r
def runsmall(k):
 from small7 import light
 return light((k,'C2'))
if __name__=='__main__':
 if 'center'in sys.argv:
    with cf.ThreadPoolExecutor(6)as pp:rows=list(pp.map(runsmall,feedback4.cases()))
    write('center_c2.csv',rows)
 if 'full'in sys.argv:
    with cf.ThreadPoolExecutor(8)as pp:
        jobs=[pp.submit(clean,k)for k in feedback4.cases()]
        for job in cf.as_completed(jobs):
            if job.exception():print(job.exception(),flush=True)
    write('closed.csv',[job.result()for job in jobs])
