from actual3 import *
import fcntl
def spot():
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    target=r/'smoke3'/key
    target.mkdir(exist_ok=True,parents=True)
    with (target/'lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for name,v in versions:
            dest=target/name
            proof=dest/'verified.json'
            if dest.exists() and not (proof.exists()and proof.stat().st_size):
                dest.rename(target/(name+'-partial-'+str(time.time_ns())))
            if not dest.exists():check_native.encode(exe,key,v,dest,r/name/key/'stream.bin')
            z=json.loads(proof.read_text())
            assert z['exact']and z['checked']==3 and z['encoder']==sha(exe/'EncoderApp') and z['decoder']==sha(exe/'DecoderApp')
            assert z['input']==sha(dest/'stream.bin')==sha(r/name/key/'stream.bin')
            assert z['output']==sha(dest/'encoder.yuv')==sha(dest/'rec.yuv')==sha(r/'smoke2'/key/'S2-med/rec.yuv')
            assert f'ATG E9 encoder compiled=8 revision=S3 mode={11+v}\n' in (dest/'encoder.log').read_text()
            subprocess.run(['sync','-f',r],check=True)
            print(name,'verified',z['bits'],flush=True)
if __name__=='__main__':verify();spot()
