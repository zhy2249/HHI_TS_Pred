from native104 import *
base=R/'fromzip'
m=base/'HHI/bin/release'
p=base/'retest'
p.mkdir(exist_ok=True)
src=R/'segments/probe.yuv';b=p/'test.bin'
cfg=base/'HHI/cfg'
assert sha(src)==rows(R/'segments/test.csv')[0]['raw']
with tempfile.TemporaryDirectory(dir=p)as tmp:
    enc=P(tmp)/'a.yuv';dec=P(tmp)/'b.yuv'
    args=[m/'EncoderApp','-c',cfg/'encoder_lowdelay_nx2High.cfg','-c',cfg/'per-sequence/RaceHorsesC.cfg','-i',src,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',b,'-o',enc]
    s,c,r=exec_checked(args,p,'encoder.log')
    assert 'E10.4 encoder compiled=1 revision=L1 profile=1'in s
    ref=next(x for x in rows(R/'serial/check.csv')if x['candidate']=='L1')
    assert sha(b)==ref['stream']and sha(enc)==ref['samples']
    for app in ['DecoderApp','DecoderAnalyserApp']:
        text,_,_=exec_checked([m/app,'-b',b,'-o',dec],p,app+'.log')
        assert 'revision=L1 profile=1'in text and text.count('(OK)')==2 and sha(dec)==ref['samples']
    write(base/'reencode.json',json.dumps(dict(source=sha(base/'HHI/E104-SHA256SUMS'),encoder=sha(m/'EncoderApp'),stream=sha(b),expected=ref['stream'],samples=sha(dec),frames=2),indent=1))
    sync();print('source zip re-encoding verified')



