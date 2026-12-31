from cohort import *
from observe101 import collect
def files():
    root=P('/home/zhy/.codex/worktrees/atg-e101/HHI_TS_pred/runs/atg_e101_20261218')
    assert R==root==R.resolve()
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],check=True,cwd=R/'delivery')
    assert len(rows(M/'Final/native_points.csv'))==40
    obs=sha(R10/'observe/Observer');seq=list(sources(TAGS+['classB','freshB']))
    assert len(seq)==81
    drop=[]
    for sc,k,n,src in seq:
        x=R/'trace'/k
        r=json.loads((x/'receipt.json').read_text())
        s=R10/'trace'/k/'receipt.json';old=json.loads(s.read_text())
        assert old['input']==sha(src/'input.bin') and old['observer']==obs and r['source']==sha(s)
        for i in range(n):
            for typ in ('events','nodes'):
                f=x/(str(i)+'.'+typ);assert r['files'][f.name]==sha(f)
                drop.append(f)
    assert len(drop)==2976
    save={}
    for g in ('fit','trail'):
        s=rows(R/g/'coverage.csv');assert len(s)==20
        for v in s:
            q=int(v['g']);assert 0<=q<20
            f=R/g/(str(q)+'.u16')
            assert f.stat().st_size==int(v['sample'])*(482 if g=='fit'else 192)
            save[str(f.relative_to(R))]=sha(f);drop.append(f)
    assert len(save)==40 and (R/'features').exists()and (R/'trainsup').exists()
    for z in rows(M/'Final/native_points.csv'):
        p=R/'independent'/z['name']/z['case'];r=json.loads((p/'verified.json').read_text())
        assert r['md5']==3 and r['sha256']==sha(p/'stream.bin')==z['sha256']and r['recon']==r['decoder_recon']==r['encoder_recon']==z['recon']
        if z['name']=='Current':continue
        for image in p.glob('ckpt_EncoderApp_*.dmtcp*'):
            assert image.name.endswith(('.dmtcp','.dmtcp.temp'))
            drop.append(image)
        raw=p/'rec.yuv'
        if raw.exists():assert sha(raw)==r['recon'];drop.append(raw)
    assert len(set(drop))==len(drop)and all(q.is_file()and q==q.resolve()and q.is_relative_to(root) for q in drop)
    record=dict(bytes=sum(q.stat().st_size for q in drop),count=len(drop),rebuild=save)
    write(R/'cache-receipt.json',json.dumps(record,indent=1));sync()
    for q in drop:q.unlink()
    sync()
    print('removed',record['count'],'reproducible files',record['bytes'],'bytes',record['bytes']/2**30,'GiB')
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],check=True,cwd=R/'delivery')
def regenerate():
    with futures.ThreadPoolExecutor(3)as worker:list(worker.map(collect,list(sources(TAGS+['classB','freshB']))))
    for name in ['features','trainsup']:subprocess.run([R/name,R,','.join(FITTING)],check=True)
    for name,h in json.loads((R/'cache-receipt.json').read_text())['rebuild'].items():assert sha(R/name)==h
if __name__=='__main__':
    if sys.argv[1]=='clear-completed':files()
    if sys.argv[1]=='recover':regenerate()
