from measure7 import *
Z=f/'border';Z.mkdir(exist_ok=True)
def buildedge():
 d=(A/'CommonLib/TrQuant.cpp').read_text()
 i=d.index('static_vector<uint32_t, 1 << SIGN_PRED_MAX_NUM> TrQuant::xCalcSignPredCosts');j=d.index('  static_vector<uint32_t, 1 << SIGN_PRED_MAX_NUM> prdCosts',i)
 d=d[:i]+(f/'pass7.h').read_text()+'\n'+d[i:j]+(f/'border.inc').read_text()+d[j:]
 p=Z/'TrQuant.cpp';synced(p,d)
 codec.compile_src(e_base,p,'CommonLib',Z/'t.o',['-I'+str(A/'CommonLib')]);codec.link(e_base,'DecoderApp',[Z/'t.o'],Z/'Read')
def edges(k):
 d=cd(k);a,md,s,src=rawinfo(k,True);pr=Z/'Read';dest=d/'edges.bin'
 if not (d/'edges.json').exists():
    with tempfile.TemporaryDirectory(dir=d)as p:
        p=P(p);y=p/'out.yuv';codec.decoded(pr,s,p,md,'read',y);assert sha(y)==a['reference']
        (p/'edges.bin').replace(dest)
        with dest.open('rb')as fp:os.fsync(fp.fileno())
        save(d/'edges.json',dict(sha=sha(dest),pr=sha(pr)))
 r=load(d/'edges.json');assert sha(dest)==r['sha']and r['pr']==sha(pr)
 v=np.fromfile(dest,'i4');i=0;info=[];allx=[]
 src=archive.get_sign(d)
 for h,q in block7(k):
    if h[:5]not in src:continue
    hdr=v[i:i+10];i+=10
    assert tuple(hdr[:5])==h[:5],(h,hdr)
    m,num,first=hdr[5:8];pos=v[i:i+m];i+=m
    assert 1<=m<=4 and np.array_equal(pos,src[h[:5]][0])
    x=v[i:i+14*num].reshape(-1,14);i+=14*num
    pattern=int((q[pos,3]<0)@(1<<np.arange(m-1,-1,-1)))
    count=int(np.count_nonzero(np.abs(q[pos,3])>1))
    info.append([*hdr,count,pattern,h[6],int(np.count_nonzero(q[:,3])),h[15],h[16]])
    allx.append(x)
 assert i==len(v)
 M=np.array(info);X=np.concatenate(allx);t=X[:,7]*2-X[:,6]-X[:,8]+X[:,11]*2-X[:,10]-X[:,12]
 assert np.all(((abs(t)+1)//2)*np.sign(t)==X[:,0])
 np.savez(d/'signs.npz',a=M,x=X);print(k,len(M),len(X),flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:buildedge()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(edges,learn+dev7))
