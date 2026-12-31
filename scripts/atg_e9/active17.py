from actual17 import *
import fcntl
def test(ver):
    key='lowdelay_RaceHorsesC_s224_f3_q32'
    name=next(k for k,loc,v in versions if v==ver)
    target=r/'smoke17'/key;target.mkdir(exist_ok=True,parents=True)
    dest=target/name
    with (target/(name+'.lock')).open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ref=r/name/key/'stream.bin'
        assert ref.exists() and sha(ref)==next(x['sha256']for x in rows(r/'results17/points.csv')if x['case']==key and x['name']==name)
        proof=dest/'verified.json'
        if dest.exists() and not (proof.exists()and proof.stat().st_size):
            dest.rename(target/(name+'-partial-'+str(time.time_ns())))
        if not dest.exists():check_native.encode(exe,key,ver,dest,ref)
        z=json.loads(proof.read_text())
        assert z['exact']and z['checked']==3 and z['encoder']==sha(exe/'EncoderApp') and z['decoder']==sha(exe/'DecoderApp')
        assert z['input']==sha(dest/'stream.bin')==sha(ref)
        assert z['output']==sha(dest/'encoder.yuv')==sha(dest/'rec.yuv')==next(x['cur_sha']for x in rows(r/'results17/checks.csv')if x['case']==key and x['algorithm']==name)
        assert f'ATG E9 encoder compiled=18 revision=S17 mode={11+ver}\n' in (dest/'encoder.log').read_text()
        subprocess.run(['sync','-f',r],check=True)
        print(name,'verified',z['bits'],flush=True)
if __name__=='__main__':
    verify()
    for arg in sys.argv[1:]:test(int(arg))
