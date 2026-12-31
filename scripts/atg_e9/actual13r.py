from combine import *
import actual8,land2,land5,land6,tempfile,time
from native13 import modes,parent
from common_report import app_info
exe=r/'versions/S13R1';folder13=r/'results13'
versions=[('s13_'+label,'where13_'+label,v)for v,label in modes.items()]
primary=['main','classB','history','dev32']
extra=['hold','extra','unseen32','freshB','market']
alltags=primary+extra
def verify():
    spec=json.loads((r/'freeze13.json').read_text())
    for loc,digest in spec['hashes'].items():assert sha(w/loc)==digest,loc
    f=exe/'HHI/E9-SHA256SUMS'
    assert sha(f)=='1e045a500d5f4dc033f860cf2896d9196dd23663092859a1ff86e6468ddf39dd'
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1);assert sha(exe/'HHI'/k)==h
def link(k,n,dst,src):
    p=r/dst/k;p.mkdir(exist_ok=True,parents=True)
    for i in range(n):
        x=r/src/k/f'{i}.rbsp';y=p/x.name
        if not y.exists():os.link(x,y)
        assert sha(x)==sha(y) and y.stat().st_size>0
def prepare():
    verify();load()
    for sc in alltags:
        tasks=[z for z in inventory()if z[0]==sc]
        assert tasks
        def invoke(program,prefix,check):
            if all((r/check/k/f'{i}.rbsp').exists()and (r/check/k/f'{i}.rbsp').stat().st_size for _,k,n,p in tasks for i in range(n)):return
            print('run',program,sc,flush=True)
            subprocess.run([r/program,r,sc,prefix],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
            subprocess.run(['sync','-f',r],check=True)
        if sc in ['hold','extra']:
            for tool in (land2,land5,land6):
                with futures.ThreadPoolExecutor(2)as pool:list(pool.map(tool.run,tasks))
            invoke('mix3','s3','s3_rich')
            invoke('leaf6','tree','tree_leaf_rich')
            invoke('union8run','u8','u8_gated_hi')
            for _,k,n,p in tasks:link(k,n,'s8_fused_hi','u8_fused_hi')
            invoke('rates9c','cost9','cost9_tags')
            invoke('node9','node9','node9_tags')
            for _,k,n,p in tasks:
                link(k,n,'s9_pressure','node9_pressure');link(k,n,'s9_adaptive','node9_adaptive')
            invoke('price10','fee10','fee10_almost')
            invoke('price10b','tap10','tap10_rangeOnly')
            for _,k,n,p in tasks:
                link(k,n,'s10_pair','tap10_pair');link(k,n,'s10_pairLite','tap10_pairLite')
        if sc in extra:
            invoke('price13','s13','d13_few')
            invoke('price13b','s13','h13_pair')
            invoke('price13c','s13','where13_cap')
        for _,k,n,p in tasks:
            for name,src0,prof in versions:link(k,n,name,src0)
    plans=[('s8_fused_hi','s8_fused_hi',0xe91c),('s10_pair','s10_pair',0xe922),('s10_pairLite','s10_pairLite',0xe924)]+[(name,name,0xe910+v)for name,src0,v in versions]
    price9.rates9(plans,folder13,alltags,True,'s10_pair')
    subprocess.run(['sync','-f',r],check=True)
def gates():
    s=(t/'gates10.py').read_text().replace('versions/S10','versions/S13R1').replace('range(22)','range(26)').replace("('22','99'","('26','99'").replace('compiled=18 revision=S10','compiled=18 revision=S13R1').replace("'s10_metadata'))","'s10_metadata','s13_high','s13_high_intra','s13_lite','s13_full'))").replace("'S10'","'S13'")
    s=s.replace('            for app,k,env,ok in options:',"            if mode>=33:options.append((r/'versions/S10/DecoderApp','S10',{},False))\n            for app,k,env,ok in options:")
    s=s.replace("gates10.csv","gates13.csv")
    (t/'gates13.py').write_text(s)
    subprocess.run([sys.executable,t/'gates13.py'],check=True)
    z=rows(r/'gates13.csv')
    assert len(z)==238,len(z)
    subprocess.run(['sync','-f',r],check=True)
def setup():
    s=(t/'test_native8.py').read_text().replace('actual8','actual13r').replace('smoke8','smoke13').replace('bound8','results13').replace('compiled=10 revision=S8','compiled=18 revision=S13R1')
    (t/'spot13.py').write_text(s)
def check():
    verify();load()
    identity=app_info('S13R1');check=rows(folder13/'bits.csv')
    inputs={(x['case'],x['name']):x['sha256'] for x in check}
    samples=sorted([z for z in inventory()if z[0]in alltags],key=lambda z:(z[2],-int(z[1].split('_q')[-1]),z[1]))
    assert len(samples)==61,len(samples)
    ctrl={x['case']:x['cur_sha']for x in rows(r/'report10/s10_verification.csv')+rows(r/'report10/b8_verification.csv')}
    prevsha=sha(src/'DecoderApp')
    def establish(a):
        tag,k,n,p=a
        assert sha(p/'input.bin')==inputs[k,'Current']
        if k in ctrl:return k,ctrl[k]
        dest=folder13/'references'/k
        proof=check_native.decode(src/'DecoderApp',p/'input.bin',dest,k,n,p,-1)
        (dest/'rec.yuv').unlink()
        return k,proof['output']
    with futures.ThreadPoolExecutor(2) as pool:references=dict(pool.map(establish,samples))
    def trial(task):
        point,name,prof,app=task
        sc,k,n,p=point
        srcfile=r/name/k/'stream.bin'
        assert sha(srcfile)==inputs[k,name]
        dest=folder13/'native'/name/k
        rec=dest/'ok.json'
        if rec.exists()and rec.stat().st_size:z=json.loads(rec.read_text())
        else:
            z=check_native.decode(app/'DecoderApp',srcfile,dest,k,n,p,prof)
            assert z['output']==references[k]
            z.update(algorithm=name,reference=prevsha,cur_sha=references[k])
            (dest/'rec.yuv').unlink()
            rec.write_text(json.dumps(z,indent=2))
            with rec.open('rb')as fp:os.fsync(fp.fileno())
            print(time.asctime(),k,name,flush=True)
        assert z['checked']==n and z['profile']==prof and z['output']==references[k]==z['cur_sha']
        assert z['input']==sha(srcfile)and z['decoder']==sha(app/'DecoderApp')
        return z
    data=[]
    with futures.ThreadPoolExecutor(3) as pool:
        for name,prof,app in [('s8_fused_hi',12,r/'versions/S8'),('s10_pair',18,r/'versions/S10'),('s10_pairLite',20,r/'versions/S10')]+[(nm,v,exe)for nm,_,v in versions]:
            points=samples if prof>=22 else [z for z in samples if z[0] in ('hold','extra')]
            z=list(pool.map(trial,[(p,name,prof,app)for p in points]))
            print(name,len(z),sum(x['frames']for x in z),flush=True)
            data.extend(z)
            subprocess.run(['sync','-f',r],check=True)
    assert len(data)==280
    save(folder13/'checks.csv',data)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    if sys.argv[1]=='prepare':setup();prepare()
    elif sys.argv[1]=='gates':gates()
    elif sys.argv[1]=='check':check()
    else:raise ValueError()
    print('success',sys.argv[1],flush=True)
