"""Remux, cost and decode the same E8.3 streams as the native writer. Internal price never stands in for output bytes."""
import json,sys,subprocess,os,re,csv
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'atg_e81'))
from streams import count,sha,rewrite
from validate import signal,decode
modes={1:('e41',0xe414),3:('selected',0xe811),5:('2_plainwide',0xe831),6:('2_sparse83',0xe832)}
def emit(root,scope,stage,methods,exe=None):
 rows=[]
 for name in (root/(scope+'.txt')).read_text().splitlines():
    role,case,n=name.split()
    n=int(n);folder=root/'data'/case
    ref=json.loads((folder/'ready.json').read_text())
    current=(folder/'input.bin').read_bytes()
    for mode in methods:
        key,mark=modes[mode]
        alt=root/stage/case/key
        unmarked,gain=rewrite(current,folder,alt,n)
        blob=signal(unmarked,mark);path=alt/'trial.bin'
        path.write_bytes(blob)
        payload=sum(8*((folder/f'{i}.rbsp').stat().st_size-(alt/f'{i}.rbsp').stat().st_size) for i in range(n))
        if exe:
            hashes=decode(exe,path,mode,n,alt/'decode.log')
            assert hashes==ref['md5'],case
        x=dict(scope=role,case=case,mode=mode,n=n,src=count(current),bits=count(blob),total=8*len(blob),payload=payload,
               escape=sum(gain)-payload,sps=count(blob)-count(unmarked),net=count(current)-count(blob),sha256=sha(blob),pic=gain,verified=bool(exe))
        assert x['net']==payload+x['escape']-x['sps']
        rows.append(x)
        print(case,mode,x['net'],flush=True)
 (root/stage/'marked.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
 root,scope,stage,exe,*ids=sys.argv[1:]
 emit(Path(root),scope,stage,list(map(int,ids)),Path(exe) if exe!='-' else None)
