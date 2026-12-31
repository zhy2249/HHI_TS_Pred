from actual8 import *
import actual8
from native9b import names
versions=[('s9_'+s,'node9_'+s,v)for v,s in names.items()]
exe=r/'versions/S9'
def scopes(tag):
    assert tag in ('bound9','btest9')
    return actual8.scopes('bound8'if tag=='bound9'else 'btest8')
def verify9():
    lock=json.loads((r/'freeze9.json').read_text())
    for loc,h in lock['hashes'].items():
        # The working encoder may already be a later profile. Check the exact frozen source.
        path=exe/'HHI'/loc if loc.startswith('source/')else w/loc
        assert sha(path)==h,loc
    f=exe/'HHI/E9-SHA256SUMS'
    assert sha(f)=='2e6b68e84447210efcba0ddf07118473a0c4ed8f8382a56b2d8311b23fd44225'
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1)
        assert sha(exe/'HHI'/k)==h
def prep(tag):
    verify9();load()
    scopes=['main','classB','history','dev32','market','unseen32']if tag=='bound9'else ['freshB']
    for scope in scopes:
        items=[(s,k,n,p)for s,k,n,p in inventory()if s==scope];assert items
        if scope in ['market','unseen32','freshB']:
            for tool,prefix,check in [('rates9c','cost9','tags'),('node9','node9','tags')]:
                if not all((r/(prefix+'_'+check)/k/f'{i}.rbsp').is_file()and (r/(prefix+'_'+check)/k/f'{i}.rbsp').stat().st_size>0 for _,k,n,p in items for i in range(n)):
                    subprocess.run([r/tool,r,scope,prefix],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
                    subprocess.run(['sync','-f',r],check=True)
        for _,k,n,p in items:
            for name,loc,v in versions:
                dst=r/name/k;dst.mkdir(exist_ok=True,parents=True)
                for i in range(n):
                    x=r/loc/k/f'{i}.rbsp';y=dst/x.name
                    if not y.exists():os.link(x,y)
                    assert sha(x)==sha(y)and y.stat().st_size
    controls=[('s3_synth','s3_synth',0xe918),('s8_joint','s8_joint',0xe91a),('s8_fused','s8_fused',0xe91b),('s8_fused_hi','s8_fused_hi',0xe91c)]
    price9.rates9(controls+[(z,z,0xe910+v)for z,k,v in versions],r/tag,scopes,True,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
def gates9():
    s=(t/'gates8.py').read_text().replace('versions/S8','versions/S9').replace('({},21)','({},25)').replace('range(14)','range(18)').replace("('14','99'","('18','99'").replace('compiled=10 revision=S8','compiled=14 revision=S9').replace("'s8_leaf'))","'s8_leaf','s9_pressure','s9_early','s9_adaptive','s9_node64'))").replace("'S8'","'S9'")
    s=s.replace('            for app,k,env,ok in options:',"            if mode>=25:options.append((r/'versions/S8/DecoderApp','S8',{},False))\n            for app,k,env,ok in options:")
    s=s.replace("gates8.csv","gates9.csv")
    (t/'gates9.py').write_text(s)
    subprocess.run([sys.executable,t/'gates9.py'],check=True)
    z=rows(r/'gates9.csv')
    assert len(z)==154,len(z)
    subprocess.run(['sync','-f',r],check=True)
def decode9(tag):
    verify9()
    # Use a frozen S3 baseline reconstruction. The baseline hash and exact POC checks are mandatory.
    s=(t/'actual8.py').read_text().split('def decode(tag):',1)[1].split("if __name__=='__main__':")[0]
    s='from actual9b import *\ndef decode9check(tag):'+s.replace('verify();','verify9();').replace("app_info('S8')","app_info('S9')").replace("tag=='bound8'","tag=='bound9'")
    (t/'check9b.py').write_text(s)
    import check9b
    check9b.decode9check(tag)
def spot9():
    s=(t/'test_native8.py').read_text().replace('from actual8 import','from actual9b import').replace('smoke8','smoke9').replace('bound8','bound9').replace('compiled=10 revision=S8','compiled=14 revision=S9').replace('    verify()','    verify9()')
    (t/'spot9.py').write_text(s)
def compat():
    load();verify9()
    records=rows(r/'report8/s8_verification.csv')
    points={k:(n,p) for _,k,n,p in inventory()}
    def sample(v):
        k=v['case'];n,p=points[k];folder=r/'compat9'/v['algorithm']/k
        f=r/v['algorithm']/k/'stream.bin';proof=folder/'ok.json'
        assert sha(f)==v['input']
        if proof.exists()and proof.stat().st_size:z=json.loads(proof.read_text())
        else:
            z=check_native.decode(exe/'DecoderApp',f,folder,k,n,p,int(v['profile']))
            assert z['output']==v['cur_sha']
            (folder/'rec.yuv').unlink()
            proof.write_text(json.dumps(z))
            with proof.open('rb')as fp:os.fsync(fp.fileno())
        assert z['decoder']==sha(exe/'DecoderApp')and z['output']==v['cur_sha']and z['checked']==n and z['input']==v['input']
        return dict(name=v['algorithm'],**z)
    with futures.ThreadPoolExecutor(2)as pool:
        rec=list(pool.map(sample,records))
    save(r/'compat9/old.csv',rec)
    assert len(rec)==180
    print('old streams',len(rec),sum(x['checked']for x in rec))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    arg=sys.argv[1];tag=sys.argv[2]if len(sys.argv)>2 else 'bound9'
    assert tag in ('bound9','btest9')
    if arg=='prepare':spot9();prep(tag)
    elif arg=='gates':gates9()
    elif arg=='decode':decode9(tag)
    elif arg=='compat':compat()
    else:raise ValueError(arg)
    print('complete',arg,tag,flush=True)
