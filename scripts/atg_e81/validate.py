"""Short fixed-decision remux with an in-band SPS, then check using native DecoderApp."""
import sys,json,re,csv
from pathlib import Path
from streams import sha,read,rewrite,count,nal,typ,escape
def signal(data,version):
    out=bytearray()
    n=0
    for pre,unit in nal(data):
        if typ(unit)==17:
            n+=1
            preamble=unit[:1+(unit[0]&1)]
            raw=unit[len(preamble):].replace(b'\0\0\3',b'\0\0')
            x=int.from_bytes(raw,'big')
            k=(x&-x).bit_length()-1
            assert (0<=k<8) and not ((x>>(k+1))&1)
            suffix=((x>>(k+2))<<25)|(1<<24)|(1<<16)|version
            marked=((suffix*2+1)<<k).to_bytes(len(raw)+3,'big')
            unit=preamble+escape(marked)
        out+=pre+unit
    assert n==1
    return bytes(out)

import subprocess,os,resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
models=['current','e41','e8','selected','share']
codes=[0,0xe414,0xe801,0xe811,0xe812]
def emit(root,dest,name,n,i):
    folder=root/'data'/name
    alt=root/dest/name/models[i]
    src=(folder/'input.bin').read_bytes()
    bare,gain=rewrite(src,folder,alt,n)
    result=signal(bare,codes[i])
    blob=alt/'trial.bin'
    blob.write_bytes(result)
    rbsp=[8*((folder/f'{j}.rbsp').stat().st_size-(alt/f'{j}.rbsp').stat().st_size) for j in range(n)]
    return blob,dict(case=name,mode=i,frames=n,rbsp=sum(rbsp),epb=sum(gain)-sum(rbsp),
       signal=count(result)-count(bare),net=count(src)-count(result),bits=count(result),orig=count(src),hash=sha(result),
       poc_gains=gain)
def decode(exe,src,mode,n,log,rec=None):
    cmd=[str(exe),'-b',str(src)]
    if rec:cmd+=['-o',str(rec)]
    with log.open('wb') as f:code=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT).returncode
    out=log.read_text(errors='replace')
    md5=re.findall(r'\[MD5:([0-9a-fA-F]{32},[0-9a-fA-F]{32},[0-9a-fA-F]{32}),\(OK\)\]',out)
    if code or len(md5)!=n or f'ATG E8.1 SPS mode={mode}' not in out or 'TS_FIXED_PREDICTOR=current' not in out:
        raise ValueError((src,code,len(md5),out[-640:]))
    return md5
def check(root,cohort,dest,exe):
    rows=[]
    for line in (root/(cohort+'.txt')).read_text().splitlines():
        key,name,n=line.split()
        n=int(n);folder=root/'data'/name
        ref=json.loads((folder/'ready.json').read_text())['md5']
        for i in (1,2,3):
            path,entry=emit(root,dest,name,n,i)
            entry['md5']=decode(exe,path,i,n,path.parent/'native.log')
            assert entry['md5']==ref
            entry['role']=key
            rows.append(entry)
            print(name,i,entry['net'],flush=True)
    (root/dest/'verified.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
    root,cohort,dest,exe=sys.argv[1:5]
    check(Path(root),cohort,dest,Path(exe))
