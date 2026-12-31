from actual13r import *
import fcntl
def run(cmd):
    verify()
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    scope,k,n,p=next(v for v in inventory()if v[1]==key)
    original=(p/'input.bin').read_bytes()
    for name,loc,prof in versions:
        if cmd and prof!=cmd:continue
        work=r/'confirm13r'/key/name;work.mkdir(parents=True,exist_ok=True)
        bit=work/'desired.bin'
        bit.write_bytes(signal(rewrite(original,p,r/loc/key,3)[0],0xe910+prof))
        rec=check_native.decode(exe/'DecoderApp',bit,work,key,n,p,prof)
        assert rec['output']==sha(r/'smoke2'/key/'S2-med/rec.yuv')
        print(name,'passed',count(bit.read_bytes()),flush=True)
        if cmd:
            dest=r/'smoke13'/key/name;dest.parent.mkdir(parents=True,exist_ok=True)
            with (dest.parent/(name+'.lock')).open('a')as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                if dest.exists()and not ((dest/'verified.json').exists() and (dest/'verified.json').stat().st_size):
                    dest.rename(dest.with_name(name+'-prior-'+str(int(time.time()))))
                if not dest.exists():check_native.encode(exe,key,prof,dest,bit)
                assert sha(dest/'stream.bin')==sha(bit) and sha(dest/'rec.yuv')==rec['output']==sha(dest/'encoder.yuv')
                subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':run(int(sys.argv[1]))
