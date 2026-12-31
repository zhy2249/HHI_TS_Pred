from recode import *
def native(t):
 key,cfg=t;group=int(key[-1]);d=R/'program'/key;out=R/'native'/key/cfg;out.mkdir(exist_ok=True,parents=True)
 wanted=load('freeze.json')[key];ids=load(d/'build.json')
 base=X/'pilot'/cfg/'old0';src=base/'v.bin'
 n=41 if cfg=='RA'else 9
 mark=wanted['identity'];tag=wanted['tag']
 if (out/'receipt.json').exists():
    receipt=load(out/'receipt.json')
    assert receipt['sha']==sha(out/'v.bin')and receipt['model']==wanted['sha256'];return
 with (out/'encode.log').open('wb') as f:
    cmd=load(base/'command.json');cmd[0]=str(d/'EncoderApp')
    subprocess.run(cmd,cwd=out,check=True,env=old.env(),stdout=f,stderr=subprocess.STDOUT)
 log=(out/'encode.log').read_text()
 assert 'Total Time:'in log and f'identity=0x{mark} weights={tag}'in log,(key,cfg,log[:400])
 digest=sha(base/'enc.yuv')
 assert sha(out/'enc.yuv')==digest
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',log)
 assert len(md)==n
 txt=decoded(d/'DecoderApp',out/'v.bin',out,md,'dec',out/'dec.yuv')
 assert sha(out/'dec.yuv')==digest and f'weights={tag}'in txt
 (out/'alt').mkdir(exist_ok=True)
 decoded(d/'Mirror',src,out,md,'mirror')
 raw=src.read_bytes()
 same,ch=old.rewrite(raw,out,out,n);assert same==raw and not any(ch)
 new,ch=old.rewrite(raw,out,out/'alt',n)
 assert signal(new,int(mark,16),int(tag,16))==(out/'v.bin').read_bytes()
 seek=0
 if cfg=='RA':
    ns=old.nal((out/'v.bin').read_bytes());idx=[j for j,(_,u)in enumerate(ns)if old.typ(u)==17];assert len(idx)==2
    synced(out/'cra.bin',b''.join(p+u for p,u in ns[idx[1]:]))
    cmd=[d/'DecoderApp','-b',out/'cra.bin','-o',out/'seek.yuv','--OutputBitDepth=10','--SEIDecodedPictureHash=1']
    log=subprocess.check_output(cmd,cwd=out,env=old.env(),stderr=subprocess.STDOUT)
    seek=log.count(b'(OK)');assert seek==9 and (out/'seek.yuv').read_bytes()==(out/'dec.yuv').read_bytes()[32*128*128*3:]
 bad=R/'program'/('B-'if key.startswith('A')else'A-')
 if key.startswith(('B-','A-')):
    q=subprocess.run([R/'program'/(bad.name+str(group))/'DecoderApp','-b',out/'v.bin'],cwd=out,capture_output=True)
    assert q.returncode!=0 and b'E10 weight fingerprint mismatch'in q.stdout+q.stderr
 record=dict(arm=key,cfg=cfg,group=group,n=n,md5=len(md),seek=seek,version=mark,tag=tag,model=wanted['sha256'],bytes=(out/'v.bin').stat().st_size,sha=sha(out/'v.bin'),recon=digest,replay_match=True,other_reject=True)
 save(out/'receipt.json',record)
 print(time.ctime(),key,cfg,n,seek,record['bytes'],flush=True)
if __name__=='__main__':
 jobs=[(f'{setname}-{g}',cfg)for cfg in ('LB','RA')for setname in ('A','B')for g in [1,2,3]]
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(native,jobs))
