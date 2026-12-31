"""Optional post-build test. Only a generated two-frame pattern. No raw video assets needed."""
from pathlib import Path
import hashlib,os,subprocess,sys,csv,tempfile
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rows(f):
    with f.open()as fd:return list(csv.DictReader(fd))
def pattern():
    for i in range(2):
        for y in range(256):
            for col in range(256):
                x=col-3*i
                yield 77 if 40<=y<109 and 61+i*4<=col<125+i*4 else 35+(x+y)%118+(x//24%2)*24+((x//4^y//2)%16)*3
        for plane in (0,1):
            for y in range(0,256,2):
                for col in range(0,256,2):yield 120+(col-3*i+plane*y)%29
def test(root,tag,expected=None):
    assert __debug__
    raw=bytes(pattern())
    cfg=root/'cfg'
    apps=root/'bin/release'
    if expected is None:
        qp=Path(__file__).resolve().parent/'results/verification/portable.csv'
        expected=next(x for x in rows(qp)if x['tag']==tag)
    env={k:v for k,v in os.environ.items()if not k.startswith(('HHI_ATG','TS_','E10_','E101_','E102_','E103_','E104_','E11_','E9_','ATG_'))}
    name=tag.replace('_off','')
    if tag.endswith('_off'):env['HHI_ATG_E11_POLICY']='0'
    use=int(not tag.endswith('_off'))
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp);src=d/'probe.yuv';dst=d/'enc.yuv';rec=d/'dec.yuv';b=d/'stream.bin'
        src.write_bytes(raw)
        def call(args):
            p=subprocess.run(list(map(str,args)),cwd=d,env=env,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            return p.stdout.decode(errors='replace')
        s=call([apps/'EncoderApp','-c',cfg/'encoder_lowdelay_nx2High.cfg','-c',cfg/'per-sequence/RaceHorsesC.cfg','-i',src,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',b,'-o',dst])
        assert f'revision={name} policy={use}'in s
        if expected:assert sha(b)==expected['stream'] and sha(dst)==expected['samples']
        for app in ['DecoderApp','DecoderAnalyserApp']:
            log=call([apps/app,'-b',b,'-o',rec])
            assert log.count('(OK)')==2 and sha(rec)==sha(dst)
            assert f'revision={name} profile={use}'in log,log[:340]
        print(tag,'2 synthetic frames verified',sha(b),flush=True)
        return dict(tag=tag,mode=use,raw=sha(src),stream=sha(b),samples=sha(dst),encoder=sha(apps/'EncoderApp'),decoder=sha(apps/'DecoderApp'),analyser=sha(apps/'DecoderAnalyserApp'))
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('python3 smoke.py /path/to/HHI T1')
    test(Path(sys.argv[1]).resolve(),sys.argv[2])

