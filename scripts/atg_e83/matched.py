"""One native three-frame timing and byte identity control on five separate physical cores."""
from pathlib import Path
import sys,os,subprocess,concurrent.futures as cf,json
from rd import dump,summary,sha,count,decode
from point83 import run
if __name__=='__main__':
 r,bin,out=map(Path,sys.argv[1:4])
 slots=[(0,0),(1,2),(3,4),(5,6),(6,8)]
 case='lowdelay_RaceHorsesC_s224_f3_q37'
 def single(x):
    m,core=x
    os.sched_setaffinity(0,{core})
    run(r/'matched',bin/'EncoderApp','RaceHorsesC',224,3,37,m,default=m==5)
 with cf.ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(single,slots))
 rows=[]
 for m,core in slots:
    d=r/'matched'/case/f'v{m}'
    p=d/'stream.bin'
    z=p.read_bytes()
    old=r/'native'/case/f'v{m}'
    assert z==(old/'stream.bin').read_bytes()
    assert (d/'rec.yuv').read_bytes()==(old/'rec.yuv').read_bytes()
    marks,yuv,sec=summary(d/'encode.log',3,z,30)
    assert [x[-1]for x in marks]==decode(bin/'DecoderApp',p,m,3,d/'decode.log',d/'verify.yuv')
    assert (d/'rec.yuv').read_bytes()==(d/'verify.yuv').read_bytes()
    rows.append(dict(case=case,mode=m,core=core,seconds=sec,sha256=sha(z),bits=count(z),file_bits=len(z)*8,
                     encoder=sha((bin/'EncoderApp').read_bytes()),decoder=sha((bin/'DecoderApp').read_bytes()),md5_ok=3))
 dump(out/'matched.csv',rows)
 print([(r['mode'],r['seconds']) for r in rows])
