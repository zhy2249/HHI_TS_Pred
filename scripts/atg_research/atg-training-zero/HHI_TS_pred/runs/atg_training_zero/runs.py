from bank import *
import resource
train=H/'bin/release/CabacModelTraining'
def norm(name,m):
    ids=[k for k,x in stored.items()if x['part']in [*name,'dev']]
    n={k:load(task(m,k).with_suffix('.json'))['active'] for k in ids}
    w={k:max(.4,min(3.,math.sqrt(4e5/n[k])))for k in ids}
    a=defaultdict(float);total=0
    for k in ids:
        z=stored[k]
        if z['part']!='dev':
            a[z['cfg']]+=w[k]*n[k];total+=n[k]
    data=[]
    for k in ids:
        z=stored[k];dev=z['part']=='dev'
        t=1. if dev else .5*total*w[k]/a[z['cfg']]
        data.append(('valid'if dev else'train')+f'\t{k}\t{t:.14g}\t{task(m,k).relative_to(R)}\n')
    q=R/f'{name}{m}.tsv';synced(q,''.join(data))
    return q
variants={'prior':(12,6,6,1),'flat':(42,0,6,1),'share':(3,18,6,1),'strong':(2,60,6,1),'upper':(2,180,6,1)}
def one(arg):
    cfg,name,m=arg
    out=R/'solve'/cfg/(name+str(m));out.mkdir(parents=True,exist_ok=True)
    t=time.time();path=norm(name,m)
    lam,s,p,j=variants[cfg];target=out/'weights.inl'
    cmd=list(map(str,[train,'fit','--from-zero','--group',m,'--manifest',path,'--passes',p,'--ridge',lam,'--smooth',s,'--integer-passes',j,'--out',target]))
    if (out/'done.json').exists():
        lock=load(out/'done.json');assert lock['cmd']==cmd and lock['model']==sha(target);return
    print(time.ctime(),arg,'start',flush=True)
    with open(out/'log','wb')as f:
        a=subprocess.Popen(cmd,cwd=R,stdout=f,stderr=f)
        _,status,u=os.wait4(a.pid,0);a.returncode=os.waitstatus_to_exitcode(status)
    log=(out/'log').read_text()
    assert a.returncode==0,(arg,log[-350:])
    assert 'zero_checked='in log and 'seed_rows=verified'not in log and 'split=test'not in log
    data=dict(cmd=cmd,model=sha(target),cpu=u.ru_utime+u.ru_stime,elapsed=time.time()-t,rss=u.ru_maxrss,exe=sha(train),data=sha(path))
    save(out/'done.json',data)
    print(time.ctime(),arg,round(data['cpu'],2),round(data['elapsed'],2),data['rss'],log.split('split=valid weighted_current_bytes')[-1][:94].strip(),flush=True)
if __name__=='__main__':
    jobs=[(cfg,name,m) for cfg in sys.argv[1:]for name in ('A','B')for m in (1,2,3)]
    with cf.ThreadPoolExecutor(3)as pool:list(pool.map(one,jobs))
