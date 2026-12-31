from launch7 import *
import statistics as st
def nal_stats(path):
 a=list(old.nal(path.read_bytes()))
 return sum((len(pr)+len(b))*8 for pr,b in a if old.typ(b)==17),[8*(len(pr)+len(b))for pr,b in a if old.typ(b)&8]
def readY(k,folder,mode,crop):
 m=feedback4.info(k);d=folder/k/('ref'if mode=='Current' else mode)
 if crop:
    stream=d/'loop.bin';raw=d/'crop.yuv';ref=np.fromfile(raw,'u1').reshape(3,-1);w=h=128;y=d/'dec.yuv';log=d/'enc.log';dec=d/'decode.log'
 else:
    w=m['width'];h=m['height'];N=w*h*3//2
    with m['src'].open('rb')as fp:fp.seek(m['offset']*N);ref=np.frombuffer(fp.read(3*N),'u1').reshape(3,N)
    if mode=='Current':
        stream=m['stream'];log=m['log'];dec=folder/k/'C2/decode0.log';y=folder/k/'C2/base.yuv'
        t=load(wdir(k,0)/'meta.json');assert sha(stream)==t['stream']and sha(y)==t['rec']
    else:
        stream=d/'loop.bin';log=d/'enc.log';dec=d/'decode.log';y=d/'dec.yuv'
 if crop or mode!='Current':
    t=load(d/'done.json');plan=load(d/'plan.json')
    assert t['stream']==sha(stream) and sha(y)==sha(d/'enc.yuv')==t['recon']and t['md5']==3
    assert (plan.get('encoder')or plan['sha'])==sha(encpath('ref' if mode=='Current'else mode,'Encoder'))
    assert (plan.get('decoder')or plan['dec'])==sha(encpath('ref' if mode=='Current'else mode,'Decoder'))
    assert plan['cfg']==sha(e_base/'cfg/encoder_lowdelay_nx2High.cfg')and plan['seq']==sha(e_base/f"cfg/per-sequence/{m['title']}.cfg")
 out=np.fromfile(y,'<i2').reshape(3,-1);e=ref.astype(float)*4-out;n=w*h
 def score(a,b):return 10*np.log10(1020**2/np.mean(e[:,a:b]**2,1))
 vec=np.stack([score(0,n),score(n,n+n//4),score(n+n//4,n*3//2)],1)
 bits=old.count(stream.read_bytes());text=log.read_text(errors='replace')
 assert t['bits']==bits
 price=bits*m['fps']/3000
 md=re.findall(r'\[MD5:([\da-f,]+)\]',text)
 assert len(md)==3 and md==re.findall(r'\[MD5:([\da-f,]+),\(OK\)\]',dec.read_text()),(k,mode,md)
 obs=re.findall(r'^\s*3\s+a\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)',text,re.M)
 assert len(obs)==1 and np.max(abs(np.r_[price,vec.mean(0)]-np.array(obs[0],float)))<=.000051,(k,mode,obs,price,vec.mean(0))
 sps,frames=nal_stats(stream);assert len(frames)==3
 r=dict(key=k,sequence=m['title'],method=mode,width=w,height=h,start=m['offset'],x=(m['width']-w)//2,y=(m['height']-h)//2,qp=m['qp'],fps=m['fps'],n=3,bits=bits,rate_kbps=price,**dict(zip('YUV',vec.mean(0))),sps=sps,VCL=sum(frames),bytes=stream.stat().st_size,hash=hashlib.sha256(ref.tobytes()).hexdigest(),stream=sha(stream),output=sha(y),md5=len(md),cpu_s=float(re.search('Total Time: +([.0-9]+)',text)[1]),status='historic'if mode=='Current' and not crop else'native')
 rs=[dict(key=k,mode=mode,poc=i,vcl=frames[i],**dict(zip('YUV',vec[i])),md5=md[i])for i in range(3)]
 return r,rs
def summarize(crop):
 series=['Current','C2','N1']if crop else ['Current','C2']
 route=f/'center' if crop else H;tag='pilot'if crop else'fullres'
 pts=[];frames=[];gain=[]
 for k in feedback4.cases():
    for mode in series:
        r,R=readY(k,route,mode,crop);pts.append(r);frames+=R
        if mode=='Current':base=r;bf=R
        else:
            assert r['hash']==base['hash']and r['sps']==base['sps']+24
            gain.append(dict(key=k,title=r['sequence'],mode=mode,qp=r['qp'],delta_bits=r['bits']-base['bits'],delta_rate=100*(r['bits']/base['bits']-1),**{c:r[c]-base[c] for c in 'YUV'},delta_1=R[0]['vcl']-bf[0]['vcl'],same_first=R[0]['md5']==bf[0]['md5'],same_all=r['output']==base['output']))
 write(tag+'_signals.csv',pts);write(tag+'_frames.csv',frames);write(tag+'_changes.csv',gain)
 allcurves.V=f;allcurves.ledger.self_test()
 allcurves.direct(pts,[('Current',mode)for mode in series[1:]],tag)
 print(tag,'nominal test count',len(pts))
if __name__=='__main__':
 summarize(True)
 if 'full'in sys.argv:summarize(False)
