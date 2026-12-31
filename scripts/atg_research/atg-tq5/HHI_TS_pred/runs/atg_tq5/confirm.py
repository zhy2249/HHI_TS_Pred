from transfer import *
release=V/'release/HHI'
def compare(job):
 k,e=job; a=meta(k);ap=release if e==1 else root(3,4);dec=ap/'bin/release/DecoderApp'
 d=V/f'recheck/{k}/{e}';d.mkdir(exist_ok=True,parents=True)
 h=load(folder(k,3,1)/'ok.json')
 p=oldfile(k,3)
 src=d/'test.bin';synced(src,retag(p.read_bytes(),3,e))
 assert retag(src.read_bytes(),3,e,True)==p.read_bytes()
 with tempfile.TemporaryDirectory(dir=d)as td:
    v=P(td)/'recon.yuv';txt=codec.decoded(dec,src,d,a['md'],'verify',v)
    assert f'identity=0x{marker(3,e):04X}' in txt
    rec=sha(v);bits=old.count(src.read_bytes())
    if e==1:
        assert rec==h['reconstruction']and sha(src)==h['stream']
    else:
        n=a['width']*a['height']*3
        p1=P(td)/'f1.yuv';p0=P(td)/'ref.yuv'
        codec.decoded(release/'bin/release/DecoderApp',stream(k,3,1),d,a['md'],'f1',p1)
        codec.decoded(ref,a['ref'],d,a['md'],'ref',p0)
        assert sha(p1)==h['reconstruction']and sha(p0)==h['base_rec']
        assert p1.read_bytes()[:n]+p0.read_bytes()[n:]==v.read_bytes()and bits==h['bits']
    raw=pictures(k);y=np.fromfile(v,'<i2').reshape(32,-1)[:,:raw.shape[1]]
    value=float(np.mean(10*np.log10(1020**2/np.mean((raw-y)**2,axis=1))))
 r=dict(key=k,group=3,rule=e,tag=f'{marker(3,e):04X}',decoder=sha(dec),hashes=32,Y=value,bits=bits,stream=sha(src),output=rec,correspondence='full'if e==1 else'frame0+base')
 save(d/'ok.json',r);print('verified',k,e,flush=True)
 return r
def qa(k):
 m=case(k);out=V/f'recheck/{k}';out.mkdir(exist_ok=True,parents=True)
 src=V/f'local/{k}/31/stream.bin'
 for name in ['DecoderApp','DecoderAnalyserApp']:
    exe=release/f'bin/release/{name}'
    with tempfile.TemporaryDirectory(dir=out)as wd:
        y=P(wd)/'v.yuv'
        codec.decoded(exe,src,out,m['hashes'],name,y)
        assert sha(y)==sha(V/f'local/{k}/31/rec.yuv')
        codec.decoded(exe,m['stream'],out,m['hashes'],name+'0',y)
        assert sha(y)==sha(wdir(k,0)/'rec.yuv')
 print(k,'release mode and current pass',flush=True)
def native_probe(e):
 app=release if e==1 else root(3,e);d=V/f'certify/{e}';d.mkdir(exist_ok=True,parents=True)
 p=V/'native/LB3';cmd=load(p/'job.json');cmd[0]=str(app/'bin/release/EncoderApp')
 with (d/'encode.log').open('wb')as fp:subprocess.run(cmd,cwd=d,env=old.env(),stdout=fp,stderr=fp,check=True)
 assert 'TQ5 F%d identity=0x%04X'%(e,marker(3,e)) in (d/'encode.log').read_text()
 m=re.findall(r'\[MD5:([0-9a-f,]+)\]',(d/'encode.log').read_text());assert len(m)==9
 dapp=app/'bin/release/DecoderApp'
 codec.decoded(dapp,d/'v.bin',d,m,'decoder',d/'dec.yuv')
 assert sha(d/'dec.yuv')==sha(d/'enc.yuv')
 refp=X/'pilot/LB/prod3'
 assert retag((refp/'v.bin').read_bytes(),3,e)==(d/'v.bin').read_bytes()
 if e==1:assert sha(d/'enc.yuv')==sha(p/'enc.yuv')
 else:
    n=3*128*128
    assert (p/'enc.yuv').read_bytes()[:n]+(refp/'enc.yuv').read_bytes()[n:]==(d/'enc.yuv').read_bytes()
 c=dict(group=3,rule=e,cfg='LB',n=9,md5=len(m),decoder=sha(dapp),encoder=sha(cmd[0]),stream=sha(d/'v.bin'),reconstruction=sha(d/'dec.yuv'))
 save(d/'cert.json',c);print(e,'native cert OK',flush=True)
def calc4():
 rows=[];seqs=[];qpdata=[]
 for anchor in ['J3-Add','Current']:
    for title in ['PartyScene','KristenAndSara']:
        subset=[]
        for k in keys:
            t=load(V/f'recheck/{k}/4/ok.json')
            p=load(folder(k,3 if anchor!='Current'else 0,0)/'ok.json')
            if title!=p['sequence']:continue
            assert t['bits']==load(folder(k,3,0)/'ok.json')['bits']
            row=dict(model='J3-Add+F4',ref=anchor,sequence=title,key=k,qp=p['qp'],status='measured',anchor_record_status='pass',test_record_status='pass',anchor_rate_kbps=p['rate_kbps'],test_rate_kbps=t['bits']*meta(k)['fps']/32000,anchor_bits=p['bits'],test_bits=t['bits'],anchor_sha=p['stream'],test_sha=t['stream'])
            for c in 'YUV':row['anchor_psnr_'+c.lower()+'_db']=p[c];row['test_psnr_'+c.lower()+'_db']=t['Y']if c=='Y'else p[c]
            subset.append(row)
        rows.extend(subset)
        z=ledger.sequence_result(subset);assert z['status']=='complete'
        seqs.append(dict(model='J3-Add+F4',ref=anchor,sequence=title,**z))
        for q in old.qps:qpdata.append(dict(model='J3-Add+F4',ref=anchor,sequence=title,**ledger.qp_result(subset,q)))
 write(V/'F4_qps.csv',qpdata);write(V/'F4_curves.csv',seqs);write(V/'F4_points.csv',rows)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
    a=list(pool.map(compare,[(k,e)for k in keys for e in (1,4)]))
    write(V/'release.csv',a);calc4()
    list(pool.map(qa,dev+test))
    list(pool.map(native_probe,[1,4]))
