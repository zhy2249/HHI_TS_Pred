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
def test(root,tag):
    assert __debug__
    allowed=['K2','L1','L3','M1','M2','M4','J1','J1_s','J1_half','J1_full','L1_zero','off']
    if tag not in allowed:raise ValueError(str(allowed))
    cfg=root/'cfg';apps=root/'bin/release'
    pack=Path(__file__).resolve().parent/'results'
    ref=next(x for x in rows(pack/'Final/serial.csv')if x['candidate']==tag)
    mode=ref['mode'];name='L1' if tag in ('off','L1_zero')else tag.split('_')[0]
    env={k:v for k,v in os.environ.items()if not k.startswith(('HHI_ATG','TS_','E10_','E101_','E103_','E104_','E9_','ATG_'))}
    if tag=='L1_zero':env['HHI_ATG_E104']='0'
    if tag in ['J1_s','J1_half','J1_full']:env['HHI_ATG_E104_RDO']={'J1_s':'1','J1_half':'3','J1_full':'2'}[tag]
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp);src=d/'probe.yuv';dst=d/'enc.yuv';rec=d/'dec.yuv';b=d/'stream.bin'
        src.write_bytes(bytes(pattern()))
        assert sha(src)==rows(pack/'Core/WPP_Tile.csv')[0]['raw']
        def call(args):
            p=subprocess.run(list(map(str,args)),cwd=d,env=env,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            return p.stdout.decode(errors='replace')
        s=call([apps/'EncoderApp','-c',cfg/'encoder_lowdelay_nx2High.cfg','-c',cfg/'per-sequence/RaceHorsesC.cfg','-i',src,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',b,'-o',dst])
        assert f'revision={name} profile={mode}' in s
        assert sha(b)==ref['stream']and sha(dst)==ref['samples'],(sha(b),sha(dst))
        for app in ['DecoderApp','DecoderAnalyserApp']:
            log=call([apps/app,'-b',b,'-o',rec])
            assert log.count('(OK)')==2 and sha(rec)==sha(dst)
        print(name,mode,'2 frames, verified stream and reconstruction',sha(b))
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('python3 smoke.py /path/to/HHI L1')
    test(Path(sys.argv[1]).resolve(),sys.argv[2])


