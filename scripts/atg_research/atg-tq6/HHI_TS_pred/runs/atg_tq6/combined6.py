from identity6 import *
combined=root6(1,3)
def probe():
 # Read Current symbols using the S1 decoder and emit ordinary J3 for those decisions.
 loc=F/'joint'
 src=Z/'probes/3'
 for t in ('hooks.h','inline_capture.h','writer.inc','BinDecoder.cpp'):synced(loc/t,(src/t).read_bytes())
 obj=loc/'write.o'
 codec.compile_src(combined,loc/'BinDecoder.cpp','DecoderLib',obj)
 codec.link(combined,'DecoderApp',[obj],loc/'Price')
def combine(k):
 orig=dest(1,k);record=load(orig/'ok.json');d=F/'joint'/k;d.mkdir(exist_ok=True,parents=True)
 (d/'alt').mkdir(exist_ok=True)
 raw=(orig/'loop.bin').read_bytes()
 body=replaceID(raw,0xd661,0xd713)
 synced(d/'observe.bin',body);md=checks(k)
 with tempfile.TemporaryDirectory(dir=d)as td:
    f=P(td)/'mirror.yuv'
    text=codec.decoded(F/'joint/Price',d/'observe.bin',d,md,'mirror',f)
    assert sha(f)==record['output']and 'TQ6 S1 E10=3 identity=0xD713'in text
    same,change=old.rewrite(body,d,d,3)
    assert same==body and not any(change)
    out,prices=old.rewrite(body,d,d/'alt',3)
    assert first(out)==first((wdir(k,3)/'stream.bin').read_bytes())
    synced(d/'coded.bin',out)
    dec=exe(1,g=3)
    log=codec.decoded(dec,d/'coded.bin',d,md,'native',f)
    assert sha(f)==record['output']and 'TQ6 S1 E10=3 identity=0xD713'in log
    assert sha(orig/'loop.bin')==record['stream']
    res=dict(key=k,profile='S1+J3',bits=old.count(out),s1=record['bits'],deltas=' '.join(str(v)for v in prices),reference=record['stream'],stream=sha(d/'coded.bin'),md5=len(md),output=sha(f),decoder=sha(dec),mirror=sha(F/'joint/Price'))
 save(d/'ok.json',res);print(k,'J3 verified',res['bits'],flush=True)
 return res
def native(k):
 m=capture(k);anchor=load(F/'joint'/k/'ok.json')
 d=F/'joint_native'/k;d.mkdir(exist_ok=True,parents=True)
 cmd=load(dest(1,k)/'job.json')['cmd']
 cmd[0]=str(exe(1,'EncoderApp',3))
 if not (d/'job.json').exists():
    with (d/'encode.log').open('wb')as fp:subprocess.run(cmd,cwd=d,env=old.env(),stdout=fp,stderr=fp,check=True)
    save(d/'job.json',dict(cmd=cmd,encoder=sha(cmd[0])))
 assert 'TQ6 S1 E10=3 identity=0xD713'in (d/'encode.log').read_text()
 assert sha(d/'loop.bin')==anchor['stream']and sha(d/'enc.yuv')==anchor['output']
 save(d/'ok.json',dict(key=k,encoder=sha(cmd[0]),stream=anchor['stream'],recon=anchor['output'],frames=3,byte_equal=True))
 print('crosscheck native',k,flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:probe()
 if 'check'in sys.argv:
    seq=[k for k in cases if (dest(1,k)/'ok.json').is_file()]
    a=[combine(k)for k in seq]
    if len(a)==8:write(F/'joint.csv',a)
 if 'native'in sys.argv:native(dev[1])
