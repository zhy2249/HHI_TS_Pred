from runs import *
import tempfile
from zipfile import ZipFile,ZIP_DEFLATED
tool=R/'clean/HHI/bin/release/CabacModelTraining'
frozen=load(R/'freeze.json')
seed=H/'source/Lib/CommonLib/E10ModelWeights.inl'
def call(*args,ok=True):
 v=subprocess.run([tool,*args],capture_output=True,text=True)
 assert (v.returncode==0)==ok,(args,v.stderr[-350:]);return v.stdout if ok else v.stderr
def check(g):
 one=str(g); v1=Y/f'examples/g{g}/manifest.tsv';v2=Y/f'verify_tapes/g{g}/manifest.tsv'
 assert v1.read_text()==v2.read_text()
 assert sha(v1.parent/'LB_HIGH.cmt')!=sha(v2.parent/'LB_HIGH.cmt')
 with tempfile.TemporaryDirectory(dir=R) as a:
    a=P(a)
    call('export','--out',a/'base.inl');assert sha(a/'base.inl')==sha(seed)==sha(Y/'plain.inl')
    prev=Y/f'fitted/g{g}.inl'
    args=['fit','--group',one,'--manifest',v1]
    s=call(*args,'--out',a/'warm.inl')
    assert sha(a/'warm.inl')==sha(prev) and 'split=test'not in s
    assert 'validation payload increased' in call(*args,'--require-valid','--out',a/'fail.inl',ok=False)
    assert not (a/'fail.inl').exists()
    for n in (1,2):
        data=v1 if n==1 else v2
        s=call('fit','--group',one,'--manifest',data,'--from-zero','--balance-labels','--out',a/f'fit{n}.inl',*(['--initial',prev]if n==2 else[]))
        assert 'split=test'not in s and 'seed_rows=ignored-zero'in s
    assert sha(a/'fit1.inl')==sha(a/'fit2.inl') and sha(a/'fit1.inl')!=sha(R/f'zero{g}.inl')
    call('fit','--group',one,'--manifest',v1,'--from-zero','--passes','0','--out',a/'neutral.inl')
    assert sha(a/'neutral.inl')==sha(R/f'zero{g}.inl')
    print('v1 warm identical, failed guard intact, two independent capture profiles identical, zero passes neutral',g,flush=True)
    return dict(group=g,v1_warm=sha(prev),v1_rejected=True,original_trace=sha(v1.parent/'LB_HIGH.cmt'),altered_trace=sha(v2.parent/'LB_HIGH.cmt'),matched_cold=sha(a/'fit1.inl'),verified_neutral=sha(a/'neutral.inl'),trainer=sha(tool))
def chain(name):
 dst=R/'chains'/name;dst.mkdir(exist_ok=True,parents=True)
 prior=None
 report=[]
 for g in (1,2,3):
    manifest=dst/f'{g}.tsv'
    files=[('valid'if z['part']=='dev'else'train',z['cfg'],task(g,k)) for k,z in stored.items()if z['part']in [*name,'dev']]
    synced(manifest,''.join(f'{split}\t{label}\t1\t../../{f.relative_to(R)}\n'for split,label,f in files))
    out=dst/('E10ModelWeights.inl'if g==3 else f'part{g}.inl')
    c=[tool,'fit','--group',str(g),'--from-zero','--balance-labels','--require-valid','--manifest',manifest,'--out',out]
    if prior:c+=['--initial',prior]
    t=time.time()
    done=dst/f'{g}.json'
    if not done.is_file():
        with (dst/f'{g}.log').open('wb')as fp:
            run=subprocess.Popen(c,cwd=R,stdout=fp,stderr=fp)
            _,s,u=os.wait4(run.pid,0);run.returncode=os.waitstatus_to_exitcode(s)
        assert run.returncode==0
        save(done,dict(group=g,arm=name,cpu=u.ru_utime+u.ru_stime,seconds=time.time()-t,rss_kib=u.ru_maxrss,manifest=sha(manifest),out=sha(out),trainer=sha(tool)))
    x=load(done)
    assert x['out']==sha(out) and x['trainer']==sha(tool) and x['manifest']==sha(manifest)
    p=call('inspect','--initial',out)
    for j in range(1,g+1):assert frozen[f'{name}-{j}']['tag'] in p,(p,name,j)
    x['tag']=frozen[f'{name}-{g}']['tag']
    log=(dst/f'{g}.log').read_text()
    x['scored'],x['hits']=map(int,re.search(r'zero_checked=(\d+) hits=(\d+)',log).groups())
    x['accept_round'],x['accept_integer']=re.findall('accepted=(.)',log)
    report.append(x)
    print('chain',name,g,'verified',x['tag'],round(x['cpu'],1),flush=True)
    prior=out
 return report
if __name__=='__main__':
 if 'chain' in sys.argv:
    with cf.ThreadPoolExecutor(3) as pool:tests=list(pool.map(chain,('A','B','AB')))
    write(R/'chains.csv',[x for t in tests for x in t])
 else:
    write(R/'regression.csv',[check(g)for g in (1,2,3)])
