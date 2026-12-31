from stream import *
def frame_bits(buf):
 acc=[8*(len(a)+len(u))for a,u in old.nal(buf)if old.typ(u)&8]
 assert len(acc)==3
 return acc
def metrics(k,target):
 m=case(k);n=m['width']*m['height'];size=n*3//2
 with m['src'].open('rb')as f:
    f.seek(m['offset']*size);a=np.frombuffer(f.read(3*size),np.uint8).reshape(3,-1)
 b=np.fromfile(target,'<i2').reshape(3,-1)
 def score(x,y):
    d=a[:,x:y].astype(float)*4-b[:,x:y]
    return 10*np.log10(1020**2/np.mean(d*d,axis=1))
 return np.array([score(0,n),score(n,n+n//4),score(n+n//4,size)]).T
def runloop(k):
 m=case(k);cfg=root(3,3);app=cfg/'bin/release';enc=app/'EncoderApp';dec=app/'DecoderApp'
 d=V/'loop'/k;d.mkdir(exist_ok=True,parents=True)
 args=[enc,'-c',cfg/'cfg/encoder_lowdelay_nx2High.cfg','-c',cfg/f'cfg/per-sequence/{m["title"]}.cfg','-i',m['src'],'-fs',str(m['offset']),'-f','3','-q',str(m['qp']),'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','--OutputBitDepth=10','-o','enc.yuv','-b','loop.bin']
 save(d/'plan.json',dict(cmd=list(map(str,args)),encoder=sha(enc),decoder=sha(dec)))
 if not (d/'ok.enc').exists()or (d/'ok.enc').read_text()!=sha(enc):
    print(time.ctime(),'start',k,flush=True)
    with (d/'enc.log').open('wb')as f:subprocess.run(args,cwd=d,env=old.env(),stdout=f,stderr=f,check=True)
    synced(d/'ok.enc',sha(enc))
 text=(d/'enc.log').read_text()
 assert 'TQ5 F3 identity=0xD533 reference_feedback=1'in text and 'Total Time:'in text
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',text);assert len(md)==3
 txt=codec.decoded(dec,d/'loop.bin',d,md,'decode',d/'dec.yuv')
 assert 'identity=0xD533'in txt and sha(d/'enc.yuv')==sha(d/'dec.yuv')
 oldyuv=wdir(k,0)/'rec.yuv'
 disp=V/f'local/{k}/31/rec.yuv';new=d/'dec.yuv'
 prev=metrics(k,oldyuv);f1=metrics(k,disp);f3=metrics(k,new)
 check=3*m['width']*m['height']
 identical=(new.read_bytes()[:check]==disp.read_bytes()[:check])
 signals=[m['stream'],wdir(k,3)/'stream.bin',d/'loop.bin']
 v=[frame_bits(p.read_bytes())for p in signals];bits=[old.count(p.read_bytes())for p in signals]
 assert identical and v[1][0]==v[2][0]
 records=[dict(case=k,poc=i,current_vcl=v[0][i],base_vcl=v[1][i],f3_vcl=v[2][i],Y=prev[i,0],F1_Y=f1[i,0],F3_Y=f3[i,0],dY=f3[i,0]-prev[i,0],dU=f3[i,1]-prev[i,1],dV=f3[i,2]-prev[i,2])for i in range(3)]
 write(d/'frames.csv',records)
 r=dict(key=k,n=3,qp=m['qp'],current=bits[0],j3add=bits[1],F3=bits[2],vs_J3_rate=100*(bits[2]/bits[1]-1),vs_Current_rate=100*(bits[2]/bits[0]-1),**{'d'+c:float(y)for c,y in zip('YUV',(f3-prev).mean(0))},F1_dY=float((f1-prev).mean(0)[0]),firstMatch=identical,encoded=sha(enc),decoded=sha(dec),stream=sha(d/'loop.bin'),recon=sha(new),md5=len(md))
 save(d/'record.json',r)
 print(time.ctime(),k,bits,r['dY'],flush=True)
 return r
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:r=list(pool.map(runloop,[dev[1],dev[3]]))
 write(V/'feedback.csv',r)
