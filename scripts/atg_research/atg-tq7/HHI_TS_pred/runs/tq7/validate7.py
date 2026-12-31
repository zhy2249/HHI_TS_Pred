from integer7 import *
import sub7,fees
def shortcap(k):
 m=feedback4.info(k);d=cd(k);d.mkdir(exist_ok=True,parents=True)
 rec=load(wdir(k,0)/'meta.json');src=m['stream']
 assert rec['stream']==sha(src)and rec['bits']==old.count(src.read_bytes())
 w,h=m['width'],m['height'];n=w*h*3//2
 if not (d/'start.json').exists():
    with m['src'].open('rb')as fp:fp.seek(n*m['offset']);v=fp.read(3*n)
    q=np.frombuffer(v,'u1').reshape(3,n)
    q[:,:w*h].tofile(d/'Y.bin');(d/'size.txt').write_text(f"{w} {h} 3\n")
    codec.decoded(here/'reader/Trace',src,d,m['hashes'],'trace',d/'r.yuv')
    assert sha(d/'r.yuv')==rec['rec']
    save(d/'start.json',dict(n=3,h=h,w=w,hash=sha(d/'tu.bin'),bits=rec['bits'],stream=sha(src),raw=hashlib.sha256(v).hexdigest(),reference=rec['rec']))
 sub7.test=test+feedback4.cases();sub7.case=feedback4.info
 sub7.getsub(k);inputs(k,True)
def checkworld(k):
 shortcap(k);d=cd(k);z=fees.O/'shadow'/k;z.mkdir(exist_ok=True,parents=True)
 x,y=xy(k);name,gain=load(f/'candidate.json')['fixed']
 out={'Current':np.zeros(len(x),'i2'),'N1':intcalc(x,y[:,2],name,gain),'noband':intcalc(x,y[:,2],name,gain,'band'),'nophase':intcalc(x,y[:,2],name,gain,'meta'),'retrained_small':intcalc(x,y[:,2],'n4nosplit',gain)}
 C=np.stack(list(out.values()))
 out['N1'].tofile(d/'delta.i16')
 with (z/'check.dat').open('wb')as fp:
    p=0
    for n,(h,q)in enumerate(block7(k)):
        N=len(q);fp.write(struct.pack('<12i',n,*h[:6],h[8],h[15],len(C),h[11],h[16]));q[:,3].astype('<i4').tofile(fp)
        q[:,1].astype('<i2').tofile(fp);(C[:,p:p+N]+q[None,:,2]).astype('<i2').tofile(fp);p+=N
 assert p==C.shape[1];save(z/'names.json',list(out))
 fees.run(k,'shadow')
 r=fees.fees(k,'shadow')
 print(k,[(v['mode'],round(v['eq'],4))for v in r],flush=True)
 return r
if __name__=='__main__':
 with cf.ProcessPoolExecutor(6)as pool:
    rows=list(pool.map(checkworld,feedback4.cases()))
 write('pricelist.csv',sum(rows,[]))
