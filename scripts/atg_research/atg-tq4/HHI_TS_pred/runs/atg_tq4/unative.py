from ref import *
from u1 import P0
from concurrent.futures import ThreadPoolExecutor
sys.path[:0]=[str(W/'scripts'),str(wt/'atg-e9-lab/HHI_TS_pred/scripts/atg_e81')]
from streams import count
from ledger import summary
root=R/'unative'
keys=[k for k,z in cat.items()if z['scope']=='hold'and z['qp']=='37']
assert len(keys)==2
def seal():
    plan=dict(main='bit count plus Y U V PSNR, no single-point BDrate',keys=keys,selected='two development positions QP37; mixed results in local windows. Same source map preanalysis, plans carried by EP bits',plans={k:sha(R/'plans'/k/'tq4-u1.plan')for k in keys},sha={str(p.relative_to(P0)):sha(p)for p in sorted((P0/'source').rglob('*')) if p.is_file()and p.suffix in ['.cpp','.h','.inl']})
    q=R/'uplan.json'
    if q.exists():assert jsonfile(q)==plan
    else:q.write_text(json.dumps(plan,indent=2))
    print('plan',sha(q),flush=True)
def point(k):
    path=root/k;path.mkdir(exist_ok=True,parents=True)
    plan=(R/'plans'/k/'tq4-u1.plan').read_text()
    (path/'tq4-u1.plan').write_text(plan)
    p,meta=area(k);c=cat[k]
    info=source(k);seq=P0/'cfg/per-sequence'/(c['title']+'.cfg');cfg=P0/'cfg/encoder_lowdelay_nx2High.cfg'
    identity=jsonfile(E/'native/Q1'/k.replace('_q27','_q37').replace('_s160_','_s224_').replace('_s448_','_s512_')/'launch.json')
    assert sha(seq)==identity['sequence']and sha(cfg)==identity['cfg']
    fps=int(re.search(r'FrameRate\s*:\s*(\d+)',seq.read_text())[1])
    ori=(p/'input.bin').read_bytes();assert count(ori)==int(c['bits'])
    dest=path/'new.bin';rec=path/'encoded.yuv';dec=path/'decoded.yuv'
    prog=R/'TrackU';reader=P0/'bin/release/DecoderApp'
    args=list(map(str,[prog,'-c',cfg,'-c',seq,'-i',info['TQ_RAW'],'-fs',c['start'],'-f',3,'-q',c['qp'],'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',dest,'-o',rec]))
    doc=dict(case=k,args=args,cfg=sha(cfg),program=sha(prog),decoder=sha(reader),seq=sha(seq),original=sha(p/'input.bin'),raw=jsonfile(E/'local'/k/'record.json')['raw'])
    receipt=path/'plan.json'
    if receipt.exists():assert jsonfile(receipt)==doc
    else:receipt.write_text(json.dumps(doc,indent=1))
    if not dest.exists():
        with (path/'enc.log').open('wb')as f:subprocess.run(args,cwd=path,check=True,stdout=f,stderr=subprocess.STDOUT)
    enc=(path/'enc.log').read_text(errors='replace');assert 'TQ4-U1 encoder SPS D4B1' in enc and enc.count('POC ' )>=3
    assert 'plan supplied ('+str(len(plan.strip()))+' bits)'in enc
    (path/'independent').mkdir(exist_ok=True)
    argsD=[reader,'-b',dest,'-o',dec,'--OutputBitDepth=10']
    with (path/'dec.log').open('wb')as f:subprocess.run(argsD,cwd=path/'independent',stdout=f,stderr=subprocess.STDOUT,check=True)
    output=(path/'dec.log').read_text(errors='replace')
    assert 'TQ4-U1 decoder SPS D4B1'in output
    assert sha(rec)==sha(dec) and rec.stat().st_size==3*int(info['TQ_W'])*int(info['TQ_H'])*3
    h=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',output)
    assert len(h)==3
    z=next(a for a in read(E/'reference.csv')if a['case']==k)
    assert z['sha256']==sha(p/'input.bin')
    raw=dest.read_bytes()
    def metrics(s):
        import struct
        conv=lambda x:struct.unpack('>d',bytes.fromhex(x.zfill(16)))[0]
        matches=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',s,re.M)
        assert len(matches)==3
        return [dict(poc=int(p),qp=int(q),bits=int(b),y=conv(y),u=conv(u),v=conv(v),md5=m)for p,q,b,y,u,v,m in matches]
    before=metrics((p/'encode.log').read_text(errors='replace'));now=metrics(enc)
    assert [x['md5']for x in now]==h and [x['md5']for x in before]==meta['md5']
    assert sum(x['bits']for x in before)==count(ori)and sum(x['bits']for x in now)==count(raw)
    save(path/'frames.csv',[dict(case=k,method=label,**x) for label,arr in [('Current',before),('U1',now)] for x in arr])
    row=dict(case=k,reference=count(ori),actual=count(raw),ref_file=len(ori),new_file=len(raw),reference_kbps=count(ori)*fps/3000,kbps=count(raw)*fps/3000,rate_pct=(count(raw)/count(ori)-1)*100,enc_seconds=float(re.search(r'Total Time:\s*([\d.]+) sec',enc)[1]),enc_rec=sha(rec),dec_rec=sha(dec),current_sha=sha(p/'input.bin'),new_sha=sha(dest),frames_match=len(h),frames_differ=sum(x!=y for x,y in zip(h,meta['md5'])))
    for ch in 'yuv':
        val=stat.mean(x[ch] for x in before)
        assert abs(val-float(z['psnr_'+ch+'_db']))<1e-7
        row['ref_'+ch]=val;row[ch]=stat.mean(x[ch]for x in now);row['diff_'+ch]=row[ch]-val
    (path/'result.json').write_text(json.dumps(row,indent=2))
    print(k,row['rate_pct'],row['diff_y'],flush=True)
    return row
def observeU1(n,s):
    t=patch(n,s)
    if n=='EncCu':
        q='  tq3::prices.done();'
        assert t.count(q)==1
        t=t.replace(q,'''  {
    static FILE* fees=fopen("mode.csv","w");
    fprintf(fees,"%d,%u,%u\\n",cs.slice->m_poc,ctuRsAddr,unsigned(cs.picture->m_tq4Flags[ctuRsAddr]));
    fflush(fees);
  }
'''+q)
    return t
if __name__=='__main__':
    if 'build'in sys.argv:
        from observe import relink,patch
        relink(P0/'build/vscode-r',P0/'source/Lib','TrackU','Encoder',[('TrQuant','Common'),('EncCu','Encoder')],observeU1)
    seal()
    if 'go'in sys.argv:
        with ThreadPoolExecutor(4)as p:rows=list(p.map(point,keys))
        save(R/'unative.csv',rows)
