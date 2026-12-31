"""Run the recorded binary and exact original command without any checkpoint wrapper."""
from fresh import *
def direct(qp):
    assert qp in (22,32)
    key=f'lowdelay_RitualDance_s256_f8_q{qp}'
    dest=d/key;plan=json.loads((dest/'plan.json').read_text())
    if (dest/'ok.json').exists():
        one(qp);return
    with (dest/'lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert plan['encoder']==sha(src/'EncoderApp')=='ef7d35d30b16b12e9296ca0acdd953abe258bc1e894354acff4be91b91caf799'
        assert plan['decoder']==sha(src/'DecoderApp')and plan['cfg']==sha(cfg) and plan['seq']==sha(seq)
        cmd=list(map(str,[src/'EncoderApp','-c',cfg,'-c',seq,'-i',raw,'-fs',256,'-f',8,'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',dest/'stream.bin','-o',dest/'rec.yuv']))
        assert cmd==plan['cmd']
        assert not list(dest.glob('*.dmtcp'))
        if 'Total Time:' not in ((dest/'encode.log').read_text(errors='ignore')if (dest/'encode.log').exists()else ''):
            if (dest/'encode.log').exists():raise RuntimeError('archive interrupted direct job first')
            print(time.asctime(),'direct',key,sorted(os.sched_getaffinity(0)),flush=True)
            with (dest/'encode.log').open('wb')as log:
                subprocess.run(cmd,cwd=w,env=clean(),stdout=log,stderr=log,check=True)
            subprocess.run(['sync','-f',r],check=True)
    assert 'Total Time:'in (dest/'encode.log').read_text()
    one(qp)
    old=r/'retired_411'/key
    prev=re.findall(r'\[MD5:([0-9a-f,]+)\]',(old/'encode.log').read_text(errors='ignore'))
    assert prev==json.loads((dest/'ok.json').read_text())['md5'][:len(prev)]
    print(time.asctime(),'match prefix',len(prev),flush=True)
if __name__=='__main__':direct(int(sys.argv[1]))
