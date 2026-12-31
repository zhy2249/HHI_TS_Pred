"""Independent Current reader. Never inspect holdout clips during selection."""
import sys,json,re,hashlib,subprocess,os
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'atg_e81'))
from streams import read,sha
def extract(root,src,name,n,old=None):
    dst=root/'data'/name;dst.mkdir(parents=True,exist_ok=True)
    obs=root/'probe/observer'
    file=dst/'input.bin'
    code=sha(obs.read_bytes());blob=src.read_bytes()
    stamp=dst/'ready.json'
    if stamp.exists():
        data=json.loads(stamp.read_text())
        if data['hash']==sha(blob) and data['reader']==code and len(data['md5'])==n:return
    file.write_bytes(blob)
    md=read(obs,file,dst,n)
    if old:
        assert md==json.loads((old/'ready.json').read_text())['md5']
        for i in range(n):
            for suf in ('ev','view','rbsp'):
                q=str(i)+'.'+suf
                assert (old/q).read_bytes()==(dst/q).read_bytes(),(name,q)
    for i in range(n):
        assert (dst/f'{i}.extra').stat().st_size*88==(dst/f'{i}.view').stat().st_size*148
    stamp.write_text(json.dumps(dict(hash=sha(blob),md5=md,reader=code),indent=2)+'\n')
    print('ok',name,n,flush=True)
if __name__=='__main__':
    root,previous,tag=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
    if tag not in ('develop','dev','fit','extra-dev'):assert (root/'frozen.json').exists()
    for line in (root/(tag+'.txt')).read_text().splitlines():
        role,name,n=line.split()
        if role in ('new','extra'):
            extract(root,root/'native'/name/'v0/stream.bin',name,int(n))
        else:
            old=previous/'data'/name
            extract(root,old/'input.bin',name,int(n),old)
