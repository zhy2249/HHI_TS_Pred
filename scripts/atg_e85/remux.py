"""Make complete experimental streams from an independently computed arithmetic payload."""
from pathlib import Path
import sys,csv,subprocess,os,json,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'atg_e81'))
from streams import rewrite,count,sha
from validate import signal,decode
from ledger import dump
marks={0:0,1:0xe414,3:0xe811,5:0xe831,7:0xe851,8:0xe852}
def run(r,scope,stage,profiles,exe=None):
    rows=[]
    for line in (r/(scope+'.txt')).read_text().splitlines():
        role,case,n=line.split();n=int(n)
        f=r/'data'/case
        info=json.loads((f/'ready.json').read_text())
        blob=(f/'input.bin').read_bytes()
        assert sha(blob)==info['hash']
        for mode,key in profiles:
            dst=r/stage/case/key
            dst.mkdir(parents=True,exist_ok=True)
            out=dst/'trial.bin'
            if mode:
                unmarked,pics=rewrite(blob,f,dst,n)
                trial=signal(unmarked,marks[mode])
                payload=sum(8*((f/f'{i}.rbsp').stat().st_size-(dst/f'{i}.rbsp').stat().st_size) for i in range(n))
            else:trial=unmarked=blob;pics=[0]*n;payload=0
            out.write_bytes(trial)
            if exe:
                verify=decode(exe,out,mode,n,dst/'decode.log')
                assert verify==info['md5']
                if mode>=7:assert f'ATG E8.5 SPS profile={mode-6}' in (dst/'decode.log').read_text()
            row=dict(role=role,case=case,n=n,mode=mode,model=key,source_bits=count(blob),bits=count(trial),
                     total=len(trial)*8,payload=payload,escape=sum(pics)-payload,signaling=count(trial)-count(unmarked),
                     net=count(blob)-count(trial),sha256=sha(trial),md5=n if exe else '',stream=str(out.relative_to(r)))
            assert row['net']==row['payload']+row['escape']-row['signaling']
            rows.append(row)
        print(case,'ok',flush=True)
    dump(r/stage/'streams.csv',rows)
    return rows
if __name__=='__main__':
    r,scope,stage,exe,*args=sys.argv[1:]
    profiles=[(int(s.split('=')[0]),s.split('=')[1]) for s in args]
    run(Path(r),scope,stage,profiles,Path(exe) if exe!='-' else None)
