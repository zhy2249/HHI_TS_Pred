from records11 import *
from native11 import *
import timing11,smoke11
def enc_cost():
    from native11 import exec_checked
    bench=R/'timing/isolated'
    seq=W/'cfg/per-sequence/RaceHorsesC.cfg';cfg=W/'cfg/encoder_lowdelay_nx2High.cfg'
    subjects=['Current','T1','J128','J64','F4','F5','B2','H1','D1','H2']
    raw=bytes(smoke11.pattern())
    # Top left 128x128 of both synthetic I420 frames.
    small=bytearray()
    for frame in range(2):
        at=frame*256*256*3//2
        for s in (256,128,128):
            for j in range(s//2):small+=raw[at+j*s:at+j*s+s//2]
            at+=s*s
    assert len(small)==128*128*3
    bench.mkdir(exist_ok=True,parents=True);f=bench/'probe.yuv';f.write_bytes(small)
    saved=[]
    os.sched_setaffinity(0,{4})
    for i in range(2):
        for slot,name in enumerate(reversed(subjects)if i else subjects):
            home=bench/str(i)/name;home.mkdir(exist_ok=True,parents=True);mark=home/'receipt.json'
            app=REF/'EncoderApp'if name=='Current'else checkapp(name,'EncoderApp')
            dec=REF/'DecoderApp'if name=='Current'else checkapp(name)
            if not mark.exists():
                while timing11.loadcheck():time.sleep(3)
                src=home/'rec.yuv';dst=home/'decoded.yuv';bit=home/'stream.bin'
                args=[app,'-c',cfg,'-c',seq,'-i',f,'-wdt',128,'-hgt',128,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',bit,'-o',src]
                log,cpu,rss=exec_checked(args,home,'encode.log')
                if name!='Current':assert f'revision={name} policy=1'in log
                z,_,_=exec_checked([dec,'-b',bit,'-o',dst],home,'decode.log')
                assert sha(src)==sha(dst)and z.count('(OK)')==2
                rec=dict(name=name,cycle=i,slot=slot,core=4,raw=sha(f),encoder=sha(app),decoder=sha(dec),cpu=cpu,rss=rss,stream=sha(bit),samples=sha(dst),bits=count(bit.read_bytes()))
                write(mark,json.dumps(rec));sync()
                print('encode',name,i,cpu,flush=True)
            rec=json.loads(mark.read_text());assert rec['encoder']==sha(app)and rec['raw']==sha(f)
            if name not in ('D1','H2')and saved:assert rec['samples']==saved[0]['samples']
            old=next((x for x in saved if x['name']==name),None)
            if old:assert rec['stream']==old['stream']
            saved.append(rec)
    dump(bench/'cpu.csv',saved);sync()

if __name__=='__main__':
    while not (R/'timing/selection/pairs.csv').is_file():time.sleep(5)
    enc_cost()

