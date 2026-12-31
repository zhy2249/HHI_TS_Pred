"""Recheck the runtime-zero route in every delivered source profile against its raw reference."""
from native11 import *
from guide11 import release
def run():
    base=R/'timing/isolated'
    while not (base/'cpu.csv').exists():time.sleep(3)
    want=next(x for x in rows(base/'cpu.csv')if x['name']=='Current')
    src=base/'probe.yuv'
    assert sha(src)==want['raw']
    proof=[]
    for tag in release:
        sub=R/'fallback'/tag;sub.mkdir(parents=True,exist_ok=True);marker=sub/'ok.json'
        if not marker.is_file():
            bit=sub/'stream.bin';enc=sub/'rec.yuv';dec=sub/'decoded.yuv'
            app=checkapp(tag,'EncoderApp');d=checkapp(tag)
            args=[app,'-c',W/'cfg/encoder_lowdelay_nx2High.cfg','-c',W/'cfg/per-sequence/RaceHorsesC.cfg','-i',src,'-wdt',128,'-hgt',128,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
            s,_,_=exec_checked(args,sub,'encode.log',env=dict(clean(),HHI_ATG_E11_POLICY='0'))
            assert 'policy=0' in s and sha(bit)==want['stream'] and sha(enc)==want['samples'],(tag,s[:240])
            for prog in [d,checkapp(tag,'DecoderAnalyserApp')]:
                l,_,_=exec_checked([prog,'-b',bit,'-o',dec],sub,prog.name+'.log')
                assert l.count('(OK)')==2 and 'profile=0'in l and sha(dec)==want['samples']
            v=dict(tag=tag,program=sha(app),decoder=sha(d),stream=sha(bit),samples=sha(dec),frames=2)
            write(marker,json.dumps(v));sync()
        v=json.loads(marker.read_text());assert v['stream']==want['stream']and v['samples']==want['samples']
        print('fallback',tag,v['frames']);proof.append(v)
    dump(M/'verification/runtime_off.csv',proof);write(R/'fallback/complete.txt',sha(M/'verification/runtime_off.csv'));sync()
if __name__=='__main__':run()
