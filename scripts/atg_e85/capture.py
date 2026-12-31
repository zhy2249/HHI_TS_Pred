"""Read the exact Current streams with the offline causal probe, never modify earlier results."""
from pathlib import Path
import json,sys,hashlib,shutil,concurrent.futures
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'atg_e81'))
from streams import read,sha
r,old,e81=map(Path,sys.argv[1:4])
act=r/'probe/observer'
assert act.exists()
observer=sha(act.read_bytes())
def named():
    for title,start in [('RaceHorsesC',160),('FourPeople',448)]:
        for q in (22,27,32,37):
            yield f'hold lowdelay_{title}_s{start}_f3_q{q} 3\n'
(r/'hold.txt').write_text(''.join(named()))
def collect(key):
    role,name,n=key.split();n=int(n)
    src=old/'data'/name
    oldrun=e81/'native'/name/'v0'
    inp=oldrun/'stream.bin' if role=='hold' else src/'input.bin'
    dst=r/'data'/name
    dst.mkdir(exist_ok=True,parents=True)
    out=dst/'input.bin'
    stamp=dst/'ready.json'
    digest=sha(inp.read_bytes())
    if stamp.is_file():
        meta=json.loads(stamp.read_text())
        assert sha(out.read_bytes())==digest==meta['hash'] and meta['reader']==observer
        return
    shutil.copyfile(inp,out)
    if role=='hold':shutil.copyfile(oldrun/'encode.log',dst/'encode.log')
    elif (src/'encode.log').is_file():shutil.copyfile(src/'encode.log',dst/'encode.log')
    md=read(act,out,dst,n)
    if role!='hold':assert md==json.loads((src/'ready.json').read_text())['md5']
    reg=0
    for i in range(n):
        if role!='hold':
            for suffix in ['ev','view','extra','rbsp']:
                f=f'{i}.{suffix}'
                if (src/f).read_bytes()!=(dst/f).read_bytes():raise ValueError((name,f))
        z=(dst/f'{i}.s85').stat().st_size//12
        assert z>0 and (dst/f'{i}.view').stat().st_size==z*88 and (dst/f'{i}.extra').stat().st_size==z*148
        reg+=z
    stamp.write_text(json.dumps(dict(hash=digest,reader=observer,md5=md,events=reg),indent=2)+'\n')
    print(role,name,n,reg,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as ex:
    for cohort in sys.argv[4:]:
        list(ex.map(collect,(r/(cohort+'.txt')).read_text().splitlines()))

