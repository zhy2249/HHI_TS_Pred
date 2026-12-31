"""A small deterministic test of substream reset and implicit neighbour availability."""
from native104 import *
import numpy as np
root=R/'segments'
def sample():
    root.mkdir(exist_ok=True);raw=root/'probe.yuv'
    with raw.open('wb')as f:
        for i in range(2):
            y,x=np.indices((256,256));x=x-3*i
            Y=(35+(x+y)%118+(x//24%2)*24+((x//4^y//2)%16)*3)
            Y[40:109,61+i*4:125+i*4]=77
            f.write(Y.astype('u1').tobytes())
            for plane in (0,1):
                ch=120+((x[::2,::2]+plane*y[::2,::2])%29)
                f.write(ch.astype('u1').tobytes())
    return raw
modes={'wpp':['--WaveFrontSynchro=1'],'tile':['--EnablePicPartitioning=1','--TileColumnWidthArray=1','--TileRowHeightArray=2']}
def entry(tag,name,raw):
    d=root/tag/name;d.mkdir(exist_ok=True,parents=True)
    cfg=W/'cfg/encoder_lowdelay_nx2High.cfg'
    seq=W/'cfg/per-sequence/RaceHorsesC.cfg'
    exe=R/'versions'/tag if tag!='Current'else REF
    if tag!='Current':assert checkapp(tag,'EncoderApp')==exe/'EncoderApp'
    f=d/'receipt.json'
    if f.exists():
        rec=json.loads(f.read_text());assert sha(d/'probe.bin')==rec['stream'] and rec['encoder']==sha(exe/'EncoderApp')
        return rec
    with tempfile.TemporaryDirectory(dir=d)as tmp:
        enc=P(tmp)/'encoder.yuv';dec=P(tmp)/'decode.yuv'
        b=d/'probe.bin';args=[exe/'EncoderApp','-c',cfg,'-c',seq,'-i',raw,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','--PrintHexPSNR=1','-b',b,'-o',enc]+modes[name]
        lg,cpu,rss=exec_checked(args,d,'encoder.log')
        if tag!='Current':assert f'revision={tag} profile=1'in lg
        assert ('WaveFrontSynchro:1 WaveFrontSubstreams:2'in lg)if name=='wpp'else ('Tiles: 2x1'in lg and 'WaveFrontSynchro:0 WaveFrontSubstreams:1'in lg),lg[:1200]
        out,dcpu,drss=exec_checked([exe/'DecoderApp','-b',b,'-o',dec],d)
        md=re.findall(r'\[MD5:([\da-f,]+),\(OK\)\]',out)
        assert len(md)==2 and sha(enc)==sha(dec)
        if tag!='Current':assert json.loads((root/'Current'/name/'receipt.json').read_text())['samples']==sha(enc)
        z=dict(tag=tag,case=name,raw=sha(raw),encoder=sha(exe/'EncoderApp'),decoder=sha(exe/'DecoderApp'),frames=len(md),samples=sha(enc),stream=sha(b),bits=count(b.read_bytes()),settings=' '.join(modes[name]),elapsed=cpu)
        write(f,json.dumps(z));print(name,tag,z['bits'],flush=True);sync()
        return z
def job(mode):
    return [entry(tag,mode,root/'probe.yuv')for tag in ['Current']+sys.argv[1:]]
if __name__=='__main__':
    sample()
    with futures.ThreadPoolExecutor(2)as pool:result=list(pool.map(job,modes))
    dump(root/'test.csv',[v for a in result for v in a]);sync()



