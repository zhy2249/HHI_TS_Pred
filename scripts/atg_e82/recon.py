"""Outside any timing window: emit both reconstructions and compare the raw bytes and MD5s."""
from pathlib import Path
import sys,csv,tempfile,hashlib,os,subprocess
from bench import measure,select,sha
def equal(x,y):
    with x.open('rb') as l,y.open('rb') as r:
        while True:
            a,b=l.read(1<<20),r.read(1<<20)
            if a!=b:return False
            if not a:return True
def main(data,original,cand,out):
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp,(out/'recon.csv').open('w') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['set','case','frames','current_sha256','e81_sha256','recon_sha256','bytes','same_current','same_branch','md5_ok_per_program'])
        for scope in ['short','long']:
            for name,md,c,b in select(data,scope):
                raw=[Path(tmp)/x for x in ['current.yuv','legacy.yuv','optimized.yuv']]
                measure(original,c,0,md,None,raw[0])
                measure(original,b,3,md,None,raw[1])
                measure(cand,b,3,md,1,raw[2])
                if not equal(raw[0],raw[2]) or not equal(raw[1],raw[2]):raise AssertionError(name)
                n=raw[2].stat().st_size
                h,wid=(480,832) if 'Race' in name else (720,1280)
                assert n==h*wid*3*len(md),(name,n)
                w.writerow([scope,name,len(md),sha(c),sha(b),sha(raw[2]),n,1,1,len(md)])
                fp.flush()
                for p in raw:p.unlink()
                print(name,'OK',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:5]))
