from stream import *
def smoke(t):
 g,cfg=t;d=V/f'native/{cfg}{g}';d.mkdir(exist_ok=True,parents=True)
 a=X/f'pilot/{cfg}/prod{g}';cmd=load(a/'command.json');ap=root(g)/'bin/release'
 cmd[0]=str(ap/'EncoderApp');cmd[2]=str(root(g)/'cfg'/P(cmd[2]).name);cmd[4]=str(root(g)/'cfg/per-sequence'/P(cmd[4]).name)
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',(a/'encode.log').read_text())
 assert len(md)==int(cmd[cmd.index('-f')+1]);save(d/'job.json',cmd)
 if not (d/'enc.ok').is_file()or (d/'enc.ok').read_text()!=sha(cmd[0]):
    with (d/'encode.log').open('wb')as log:
        subprocess.run(cmd,cwd=d,env=old.env(),stdout=log,stderr=log,check=True)
    assert 'Total Time:'in (d/'encode.log').read_text()
    synced(d/'enc.ok',sha(cmd[0]))
 assert re.findall(r'\[MD5:([a-f0-9,]+)\]',(d/'encode.log').read_text())==md
 assert retag((a/'v.bin').read_bytes(),g,1)==(d/'v.bin').read_bytes()
 dec=ap/'DecoderApp';txt=codec.decoded(dec,d/'v.bin',d,md,'decode',d/'dec.yuv')
 assert f'identity=0x{marker(g,1):04X}'in txt
 n=128*128
 enc=np.fromfile(d/'enc.yuv','<i2').reshape(-1,n*3//2);out=np.fromfile(d/'dec.yuv','<i2').reshape(enc.shape)
 cur=np.fromfile(a/'enc.yuv','<i2').reshape(enc.shape)
 print(cfg,g,'changed enc',np.sum(enc!=cur),'dec',np.sum(out!=cur),'mismatch',np.sum(out!=enc),flush=True)
 assert np.array_equal(enc,out)and np.array_equal(cur[:,n:],out[:,n:])and not np.array_equal(cur,enc)
 x=np.fromfile(cmd[6],'u1',count=enc.size).reshape(enc.shape)[:,:n].astype(np.int32)*4
 PS=lambda y:float(np.mean(10*np.log10(1020**2/np.mean((x-y[:,:n])**2,axis=1))))
 score=PS(out)
 summary=re.findall(r'^\s*(\d+)\s+a\s+([.\d]+)\s+([.\d]+)',(d/'encode.log').read_text(),re.M)
 assert len(summary)==1 and abs(score-float(summary[0][2]))<0.00006,(summary,score)
 for prog,file in [(dec,a/'v.bin'),(m1(g)/'bin/release/DecoderApp',d/'v.bin')]:
    v=subprocess.run([prog,'-b',file],cwd=d,env=old.env(),capture_output=True)
    assert v.returncode and b'E10 model mismatch' in v.stderr+v.stdout
 if g==3:
    codec.decoded(ap/'DecoderAnalyserApp',d/'v.bin',d,md,'analyser',d/'ana.yuv')
    assert sha(d/'dec.yuv')==sha(d/'ana.yuv')
 seek=0
 if cfg=='RA':
    ns=old.nal((d/'v.bin').read_bytes());idx=[i for i,(_,u)in enumerate(ns)if old.typ(u)==17]
    assert len(idx)==2
    synced(d/'cra.bin',b''.join(x+y for x,y in ns[idx[1]:]))
    log=subprocess.check_output([dec,'-b',d/'cra.bin','-o',d/'cra.yuv','--OutputBitDepth=10','--SEIDecodedPictureHash=1'],env=old.env(),cwd=d,stderr=subprocess.STDOUT)
    seek=log.count(b'(OK)')
    assert seek==9 and (d/'cra.yuv').read_bytes()==(d/'dec.yuv').read_bytes()[32*n*3:]
 a0=dict(group=g,config=cfg,n=len(md),qp=37,md5=len(md),cra=seek,changed=int(np.sum(cur!=enc)),signal=sha(d/'v.bin'),encoder=sha(ap/'EncoderApp'),decoder=sha(dec),reconstruction=sha(d/'dec.yuv'),anchor=sha(a/'enc.yuv'),baseBits=old.count((a/'v.bin').read_bytes()),bits=old.count((d/'v.bin').read_bytes()),baseY=PS(cur),outY=score,tag=f'{marker(g,1):04X}',idRejected=2)
 save(d/'verified.json',a0);return a0
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as p:rows=list(p.map(smoke,[(3,'LB'),(2,'LB'),(3,'RA')]))
 write(V/'native.csv',rows)
