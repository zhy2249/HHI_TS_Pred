from native6 import *
from reduce import deploy
def replaceID(src,oldid,newid):
 buf=bytearray();n=0
 for pre,u in old.nal(src):
    if old.typ(u)==17:
        head=u[:1+(u[0]&1)];raw=u[len(head):].replace(b'\0\0\3',b'\0\0')
        x=int.from_bytes(raw,'big')
        s=(x&-x).bit_length();assert 1<=s<=8 and (x>>s)&65535==oldid,(hex((x>>s)&65535),hex(oldid))
        x^=(oldid^newid)<<s
        u=head+old.escape(x.to_bytes(len(raw),'big'));n+=1
    buf+=pre+u
 assert n==1
 return bytes(buf)
def checks(k):
 d=dest(1,k);p=load(d/'ok.json')
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',(d/'encode.log').read_text())
 assert len(md)==3
 return md
def duplicate(k,repeat=False):
 src=dest(1,k);d=F/'duplicate'/k;d.mkdir(exist_ok=True,parents=True)
 info=load(src/'ok.json');bs=(src/'loop.bin').read_bytes();f=d/'S3.bin'
 new=replaceID(bs,0xd661,0xd663);synced(f,new)
 assert replaceID(new,0xd663,0xd661)==bs and old.count(new)==old.count(bs)
 ids=checks(k)
 with tempfile.TemporaryDirectory(dir=d)as work:
    dec=P(work)/'decoded.yuv';text=codec.decoded(exe(3),f,d,ids,'recomputed',dec)
    assert stamp(3)in text and sha(dec)==info['output']
    if repeat:
        out=deploy/'bin/release/DecoderApp'
        log=codec.decoded(out,src/'loop.bin',d,ids,'compact',dec)
        assert stamp(1)in log and sha(dec)==info['output']
        pilot=codec.decoded(deploy/'bin/release/DecoderAnalyserApp',src/'loop.bin',d,ids,'analyser',dec)
        assert stamp(1)in pilot and sha(dec)==info['output']
        for other in [f,dest(2,k)/'loop.bin',solo/f'out/5/{k}/test.bin']:
            proc=subprocess.run([out,'-b',other],cwd=d,capture_output=True,env=old.env())
            assert proc.returncode!=0 and b'profile mismatch'in proc.stdout+proc.stderr
        m=capture(k);codec.decoded(out,m['stream'],d,m['hashes'],'current',dec)
        assert sha(dec)==sha(wdir(k,0)/'rec.yuv')
 item=dict(case=k,md5=3,s1=info['stream'],s3=sha(f),bits=old.count(new),decoder_s3=sha(exe(3)),decoder_s1=sha(deploy/'bin/release/DecoderApp')if repeat else'pending',output=info['output'],same=True,wrong_rejected=3 if repeat else 0)
 save(d/'ok.json',item);print(k,'matched reconstructed residual',flush=True);return item
if __name__=='__main__':
 keys=[k for k in cases if (dest(1,k)/'ok.json').exists()]
 verify='verify'in sys.argv
 if verify:assert len(keys)==8
 items=[duplicate(k,verify)for k in keys]
 if verify:write(F/'duplicate.csv',items)
