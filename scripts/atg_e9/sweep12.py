"""Audit only this study's disposable rotating backup generations, leaving the final jobs and original failed attempts intact."""
from foundation import *
import fcntl,stat
def audit():
    assert len(rows(r/'reportB8/ritual_decoded.csv'))==76
    checks=rows(D/'atg_e9_20261217/part6/B8/single_decoder.csv')
    assert len(checks)==80 and all(int(v['frames'])==8 for v in checks)
    for q in [22,27,32,37]:
        path=r/f'fresh/lowdelay_RitualDance_s256_f8_q{q}'
        receipt=json.loads((path/'ok.json').read_text())
        assert sha(path/'stream.bin')==receipt['sha']==sha(r/'ce/data'/path.name/'input.bin')
        assert sha(path/'rec.yuv')==sha(path/'verify.yuv')==receipt['rec']
    backup=r/'rescue'
    assert backup.resolve().relative_to(r.resolve())==Path('rescue')
    with (backup/'retain.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        items=[];kept=[];files=[]
        for q in [22,27,32]:
            seq=sorted(backup.glob('p'+str(q)+'_t*'))
            for sub in seq:
                assert sub.resolve().parent==backup and not sub.is_symlink()and re.fullmatch(r'p(22|27|32)_t[0-9]+',sub.name)
                meta=json.loads((sub/'checkpoint.json').read_text())
                assert meta['q']==q and sub.name.endswith(str(meta['mtime_ns']))
                snapshot,=sub.glob('ckpt_EncoderApp_*.dmtcp')
                assert snapshot.stat().st_size==meta['size'] and not snapshot.is_symlink()
                for name in ['rec.yuv','stream.bin','encode.log','plan.json']:
                    assert sha(sub/name)==meta[name]
                assert sha(sub/'plan.json')==sha(r/f'fresh/lowdelay_RitualDance_s256_f8_q{q}/plan.json')
                if sub==seq[-1]:
                    kept.append(sub.name);continue
                # Only the redundant files created by retain_points.py, no shared run data.
                for p in [snapshot,sub/'rec.yuv',sub/'stream.bin']:
                    assert p.parent==sub and stat.S_ISREG(p.lstat().st_mode)
                    files.append(p)
                    items.append(dict(generation=sub.name,item=p.name,size=p.stat().st_size,links=p.stat().st_nlink))
        print('verified',len(items),'redundant backup files, retained',kept,'recoverable bytes',sum(v['size']for v in items if v['links']==1),flush=True)
        if __name__=='__main__'and sys.argv[1:]==['release']:
            assert not (backup/'released.csv').exists()
            save(backup/'released.csv',items)
            subprocess.run(['sync','-f',r],check=True)
            for p in files:p.unlink()
            subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':audit()
