"""Resume only an individual incomplete run with the verified 4.1.1 checkpoint pair."""
from take2 import *
import fcntl,shutil,time
from fresh import d
def start(q,recovery):
    assert q in [22,32] and recovery in ['init','resume','t1797483546546996332','t1797483444401408615']
    key=f'lowdelay_RitualDance_s256_f8_q{q}'
    folder=d/key
    fresh.tools=tools
    if (folder/'ok.json').is_file():fresh.one(q);return
    with (folder/'lock').open('a')as lk:
        fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if recovery!='resume':
            source=r/'rescue'/('p'+str(q)+'_'+recovery)
            old=r/'inactive_direct'/(key+'_'+str(time.time_ns()))
            old.parent.mkdir(exist_ok=True)
            if recovery=='init':
                assert q==22 and not list(folder.glob('*.dmtcp'))
            else:
                assert q==32
                prof=json.loads((source/'checkpoint.json').read_text())
                assert prof['q']==q and prof['engine']=='4.1.1'
                img,=source.glob('*.dmtcp')
                assert img.stat().st_size==prof['size']
                subprocess.run(['gzip','-t',img],check=True)
                for f in ('plan.json','stream.bin','rec.yuv','encode.log'):assert prof[f]==sha(source/f)
                assert sha(folder/'plan.json')==prof['plan.json']
            folder.rename(old)
            folder.mkdir()
            shutil.copy2(old/'plan.json',folder/'plan.json')
            if recovery!='init':
                for f in ('stream.bin','rec.yuv','encode.log'):shutil.copy2(source/f,folder/f)
                os.link(img,folder/img.name)
            (folder/'recovery-code').write_text('DMTCP4.1.1\n')
            subprocess.run(['sync','-f',r],check=True)
        else:
            assert (folder/'recovery-code').read_text().strip()=='DMTCP4.1.1'
            assert len(list(folder.glob('*.dmtcp')))==1 or 'Total Time:'in (folder/'encode.log').read_text()
    os.environ.update(E4_INTERVAL='70',E4_QUEUE_LOCK=str(d/'ckpt.lock'))
    fresh.one(q)
    doc=json.loads((folder/'ok.json').read_text())
    for p in (r/'inactive_direct').glob(key+'*'):
        log=p/'encode.log'
        if not log.exists():continue
        prev=re.findall(r'\[MD5:([0-9a-f,]+)\]',log.read_text(errors='ignore'))
        assert prev==doc['md5'][:len(prev)]
        print('prefix match',p.name,len(prev),flush=True)
    print(time.asctime(),'verified',q,flush=True)
if __name__=='__main__':start(int(sys.argv[1]),sys.argv[2])
