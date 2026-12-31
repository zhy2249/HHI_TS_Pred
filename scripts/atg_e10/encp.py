from native import *
os.sched_setaffinity(0,{10})
k='lowdelay_RaceHorsesC_s224_f3_q37';dest=R/'projected/native'
dest.mkdir(parents=True,exist_ok=True)
sc,k,n,p=at(k)
with tempfile.TemporaryDirectory(dir=dest)as tmp:
    enc=P(tmp)/'raw.yuv';b=dest/'stream.bin'
    exe=checkapp('U3p','EncoderApp')
    cmd=[exe,'-c',W/'cfg/encoder_lowdelay_nx2High.cfg','-c',W/'cfg/per-sequence/RaceHorsesC.cfg','-i',P.home()/'videos/classC/RaceHorses_832x480_30.yuv','-fs',224,'-f',3,'-q',37,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',b,'-o',enc]
    s,cpu,rss=exec_checked(cmd,dest,'encoder.log')
    assert 'revision=U3p profile=1'in s
    match=R/'common/U3/stream.bin'
    assert b.read_bytes()==match.read_bytes() and sha(enc)==baseline()[k]
    v=decode('U3p',checkapp('U3p'),1,b,dest,k,n,p,baseline()[k])
    v.update(enc_cpu=cpu,enc_rss=rss,encoder=sha(exe),expected=sha(match),bits=count(b.read_bytes()))
    write(dest/'verified.json',json.dumps(v,indent=2));sync();print('U3p encoder exact',cpu,v['bits'],flush=True)
