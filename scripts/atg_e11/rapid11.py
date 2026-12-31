from equal11 import *
def base(i):
    z=next(x for x in selected('main','37')if x['category']=='CE'[i])
    k=z['case']
    home=R/'native/Anchor'/k;mark=home/'verified.json'
    data=read_valid(mark)
    exe=REF/'EncoderApp'
    a=anchor(k)
    assert sha(exe)==json.loads((R/'identity.json').read_text())['reference']['EncoderApp']
    if data:
        assert data['sha256']==sha(home/'stream.bin')==a['sha256'];return data
    args,meta,fps=params(home,exe,z)
    launch(home,args,{},[0,2][i],meta)
    stream=home/'stream.bin';log=home/'encode.log'
    assert sha(stream)==a['sha256'] and sha(home/'rec.yuv')==baseline()[k]
    parts,psnr,cpu=official_summary(log,3,stream.read_bytes(),fps)
    with tempfile.TemporaryDirectory(dir=home)as tmp:
        f=P(tmp)/'check.yuv'
        txt,_,_=exec_checked([REF/'DecoderApp','-b',stream,'-o',f],home)
        assert txt.count('(OK)')==3 and sha(f)==baseline()[k]
    data=dict(case=k,name='Current',sha256=sha(stream),encoder=sha(exe),decoder=sha(REF/'DecoderApp'),enc_log_sec=cpu,log=sha(log),samples=baseline()[k],bits=a['bits'],file_bits=8*stream.stat().st_size,md5=3)
    write(mark,json.dumps(data));sync();return data
def run():
    # All target windows are identical to the original encoder data and restricted to three frames at QP 37.
    cases=['Current','B2','F4','J64','J128']
    def lane(i):
        out=[]
        for name in cases[i//2::4]:
            if name=='Current':x=base(i)
            else:x=complete(name,[0,2,4,6,8,10,1,3][i],'CE'[i%2],37)
            out.append({k:x[k]for k in 'case name sha256 encoder decoder enc_log_sec log samples bits file_bits md5'.split()})
        return out
    with futures.ThreadPoolExecutor(8)as p:v=sum(p.map(lane,range(8)),[])
    assert len(v)==10
    dump(R/'native/rapid.csv',v);sync()
if __name__=='__main__':run()
