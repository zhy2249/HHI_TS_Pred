"""Replay E3's exact integer probability inputs with continuous arithmetic controls."""
import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
import subprocess
import tempfile
from run import Path, digest, QPS, SEQS

def process(task):
    exe,root,seq,q,bits=task
    path=root/'main'/seq/f'Q{q}'/'ffreeze'
    data=json.loads((path/'result.json').read_text(encoding='utf-8'))
    x=data['encoder']
    if digest(path/'full.e3')!=data['stream']: raise RuntimeError('archive mismatch')
    dest=root/'matched'/seq/f'Q{q}'/str(bits)
    dest.mkdir(parents=True,exist_ok=True)
    result=dest/'result.json'
    code=dest/'full.mx'
    if result.exists():
        r=json.loads(result.read_text(encoding='utf-8'))
        if r['binary']!=digest(exe) or r['sha256']!=digest(code) or r['original']!=data['stream']:
            raise RuntimeError('cached inputs differ')
        return r
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        rec=Path(tmp)/'rec.yuv'
        def call(*words):
            p=subprocess.run([str(exe),*map(str,words)],capture_output=True,check=False,text=True)
            if p.returncode: raise RuntimeError(p.stderr)
            return p.stdout.strip()
        one=call('encode',bits,path/'full.e3',code)
        two=call('decode',bits,code,rec)
        if one!=two or digest(rec)!=data['reconstruction']:raise RuntimeError('different reconstruction')
        count,local=one.split()
        if int(count)!=x['blocks'] or abs(float(local)-x['local_bits'])>.5*x['blocks']*__import__('math').ulp(x['local_bits'])+.0001:
            raise RuntimeError('marginal law mismatch')
        r=dict(sequence=seq,qp=q,frames=x['frames'],ac_bits=bits,source_events=count,local_reference=local,
               fibre_bytes=x['bytes'],continuous_bytes=code.stat().st_size,
               difference_bytes=x['bytes']-code.stat().st_size,verified=True,original=data['stream'],
               sha256=digest(code),reconstruction=digest(rec),binary=digest(exe))
        (Path(tmp)/'ok.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
        (Path(tmp)/'ok.json').replace(result)
    return r

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True)
    p.add_argument('--runs',type=Path,required=True)
    p.add_argument('--jobs',type=int,default=1)
    args=p.parse_args()
    tasks=[(args.exe,args.runs,s,q,b) for s in list(SEQS)[:4] for q in QPS for b in (32,40)]
    values=[]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for r in pool.map(process,tasks):
            print(*(r[k] for k in ('sequence','qp','ac_bits','difference_bytes')),flush=True)
            values.append(r)
    with (args.runs/'matched.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(values[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(values)
