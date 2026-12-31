"""Dispose only of this run's two transient process snapshots following independent verification."""
from jobs import *
import fcntl
def reap(p):
    if not(p/'verify.json').is_file() or not(p/'done.json').is_file():return 0
    info=jsonfile(p/'verify.json')
    for name,f in (('rec','rec.yuv'),('rec','dec.yuv'),('hash','stream.bin')):
        assert sha(p/f)==info[name]
    assert info['md5ok']==info['frames']==jsonfile(p/'plan.json')['n']
    if info['side']=='Current' and info['case'].startswith('LB_'):
        assert jsonfile(p/'done.json')['history_match']
    guard=(p/'worker.lock').open('r')
    try:fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:return 0
    n=0
    for s in ['keep0.dmtcp','keep1.dmtcp']:
        ck=p/'checkpoint'/s
        if not ck.exists():continue
        assert ck.is_file()and not ck.is_symlink()and ck.resolve().parent==p/'checkpoint'
        n+=ck.stat().st_size
        ck.unlink()
    print(time.strftime('%F %T',time.gmtime()),info['side'],p.name,n,flush=True)
    return 1
if __name__=='__main__':
 done=set()
 while len(done)<32:
    for j in jobs:
        for s in ('Current','DQ8'):
            p=work/s/key(j)
            if p not in done and reap(p):done.add(p)
    if len(done)<32:time.sleep(65)
