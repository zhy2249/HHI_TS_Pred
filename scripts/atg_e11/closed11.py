from driver11 import *
from collections import defaultdict
experiments=R/'native'
def anchor(key):
    base={x['case']:x for x in rows(R/'reference.csv')}
    return base[key]
def selected(scope='main',which='all'):
    scopes=(PRIMARY if scope=='ce'else [scope])
    a=[x for x in rows(R/'cases.csv') if x['scope']in scopes]
    return [x for x in a if which=='all' or any(x['case'].endswith('q'+q)for q in which.split('-'))]
def item(pair):
    tag,route,z,core=pair
    k=z['case'];n=int(z['frames']);title=z['title']
    assert n<=32
    label='Q3'if tag=='H2'and route==3 else tag+str(route)if route!=1 else tag
    home=experiments/label/k;dest=home/'verified.json'
    app=checkapp(tag,'EncoderApp');dec=checkapp(tag)
    with (experiments/f'{label}-{k}.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        d=read_valid(dest)
        if d:
            assert d['encoder']==sha(app)and d['decoder']==sha(dec)and d['sha256']==sha(home/'stream.bin')and d['md5']==n
            return d
        args,meta,fps=params(home,app,z)
        env={'HHI_ATG_E11_POLICY':str(route)}
        launch(home,args,env,core,meta)
        s=home/'stream.bin';y=home/'rec.yuv';log=home/'encode.log'
        data=log.read_text()
        assert re.search(rf'revision={tag} policy={route}\s',data),data[:600]
        if tag=='H2':
            assert f'H2 DQ=1 syntax={int(route==1)}'in data
        a,psnr,time0=summary_ts(log,n,s.read_bytes(),fps)
        with tempfile.TemporaryDirectory(dir=home)as tmp:
            decoded=P(tmp)/'samples.yuv'
            h,secs,rss=exec_checked([dec,'-b',s,'-o',decoded],home)
            assert f'E11 decoder revision={tag} 'in h
            md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',h)
            assert len(md)==n and md==[u[-1]for u in a]
            assert sha(decoded)==sha(y)
            # Q1 emits the unmodified syntax. Verify through a second implementation.
            if tag=='Q1'or (tag=='H2'and route==3):
                h1,_,_=exec_checked([REF/'DecoderApp','-b',s,'-o',decoded],home,'reference.log')
                assert len(re.findall(r'\(OK\)',h1))==n and sha(decoded)==sha(y)
        ref=anchor(k)
        record=dict(scope=z['scope'],case=k,title=title,category=z['category'],start=int(z['start']),frames=n,qp=int(z['qp']),name=label,bits=count(s.read_bytes()),file_bits=s.stat().st_size*8,sha256=sha(s),rate_kbps=count(s.read_bytes())*fps/n/1000,psnr_y_db=psnr[0],psnr_u_db=psnr[1],psnr_v_db=psnr[2],status='native',encoder=sha(app),decoder=sha(dec),md5=n,samples=sha(y),current_samples=baseline()[k],input=meta['raw'],sequence=meta['sequence'],cfg=meta['cfg'],enc_log_sec=time0,dec_cpu=secs,peakrss=rss,log=sha(log))
        if route in (0,2):
            assert sha(s)==ref['sha256']and record['samples']==record['current_samples']
        if route==2:
            shadow=[dict(re.findall(r'(\w+)=([\d.-]+)',l))for l in data.splitlines()if l.startswith('E11Audit ')]
            assert shadow
            dump(home/'audit.csv',[dict(case=k,**v)for v in shadow])
        write(dest,json.dumps(record,indent=1));sync()
        print(time.asctime(),'verified',label,k,record['bits'],psnr,record['samples']==record['current_samples'],flush=True)
        return record
def start(tag,scope='main',which='all',modes='1'):
    experiments.mkdir(exist_ok=True)
    for _ in range(500):
        if(R/'versions'/tag/'identity.json').exists():break
        time.sleep(2)
    assert (R/'versions'/tag/'identity.json').exists()
    jobs=[]
    for mode in modes.split(','):
        route=int(mode.split(':')[0])
        q=mode.split(':')[1]if ':'in mode else which
        jobs.extend((tag,route,x)for x in selected(scope,q))
    cores=list(map(int,os.getenv('E11_LANES','0,2,4,6,8,10').split(',')))
    def lane(i):
        return [item((*x,cores[i]))for x in jobs[i::len(cores)]]
    with futures.ThreadPoolExecutor(len(cores))as pool:points=sum(pool.map(lane,range(len(cores))),[])
    assert len(points)==len(jobs)
    msg=tag+'_'+scope+'_'+which+'_'+modes.replace(':','-').replace(',','_')
    dump(experiments/(msg+'_points.csv'),points)
    results=[]
    for route in {x[1]for x in jobs}:
        name='Q3'if tag=='H2'and route==3 else tag+str(route)if route!=1 else tag
        for title in sorted({x['title']for x in points}):
            pp=[x for x in points if x['title']==title and x['name']==name]
            if len(pp)!=4:continue
            tab={}
            for o in pp:
                tab[title,name,o['qp']]=o
                tab[title,'Current',o['qp']]=anchor(o['case'])
            c=curve(tab,title,'Current',name)
            assert c['gap']<1.e-8
            results.append(c);print(name,title,[c[k]for k in BD],flush=True)
    if results:dump(experiments/(msg+'_curves.csv'),results)
    sync()
if __name__=='__main__':start(*sys.argv[1:])


