"""No encoding. One CPU, identical SIMD, hash and SPS validation, balanced ordering."""
import os,sys,json,csv,statistics as st,collections,itertools,re,hashlib,time,resource,subprocess
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean():
    return {k:v for k,v in os.environ.items() if not k.startswith(('LD_PRELOAD','HHI_','TS_','E8_','GEOM_'))}
def save(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def prepare(root,key,stage,outputs,scopes):
    outputs.mkdir(exist_ok=False,parents=True)
    source=[]
    for scope in scopes:
        refscope='history' if scope=='complex' else scope
        def table(folder):
            return {(x['case'],int(x['mode'])):x for x in csv.DictReader((folder/'streams.csv').open())}
        ref=table(root/('ref-'+refscope));new=table(root/(stage+'-'+scope))
        for line in (root/(scope+'.txt')).read_text().splitlines():
            _,case,n=line.split()
            data=root/'data'/case
            meta=json.loads((data/'ready.json').read_text())
            d=outputs/case;d.mkdir()
            item=dict(case=case,frames=int(n),scope=scope,ref=meta['md5'],revision=key)
            for (name,m),a in (ref|new).items():
                if name!=case:continue
                assert a['sha256']==sha(root/a['stream'])
                z=d/f'v{m}.bin';z.write_bytes((root/a['stream']).read_bytes())
                item[str(m)]=a['sha256']
            source.append(item)
    (outputs/'cases.json').write_text(json.dumps(source,indent=2)+'\n')
def run(app,path,m,info,expect,out=None,env=None):
    cmd=[str(app),'-b',str(path)]
    if out:cmd+=['-o',str(out)]
    def cpu():
        a=resource.getrusage(resource.RUSAGE_CHILDREN);return a.ru_utime+a.ru_stime
    t=cpu();z=subprocess.run(cmd,env=env or clean(),capture_output=True);extra=cpu()-t
    s=(z.stderr+z.stdout).decode(errors='replace')
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)
    flags=['SIMD=AVX2','TS_FIXED_PREDICTOR=current',f'ATG E8.1 SPS mode={m}']
    if expect=='J1':flags.append('ATG E8.3 decoder compiled=1 source=SPS implementation=J1')
    if expect=='F2':flags.append('ATG E8.4 SPS active=1')
    if expect=='new':
        flags+=['revision='+info['revision']+' source=SPS common=off',f'ATG E8.5 SPS profile={max(0,m-6)}']
    if z.returncode or md!=info['ref'] or not all(k in s for k in flags):
        raise RuntimeError((cmd,z.returncode,[k for k in flags if k not in s],s[:480],s[-430:]))
    return dict(cpu_s=float(re.search(r'Total Time:\s+([\d.]+) sec',s)[1]),external_s=round(extra,6),
                peak_KiB=int(re.search(r'VmHWM=\s+(\d+)',s)[1]),md5=len(md))
def timed(stream,output,scope,cycles,methods):
    core=sorted(os.sched_getaffinity(0));assert len(core)==1
    programs={}
    for key in methods:
        name,m,app=key.split(':',2)
        kind=name if name in ('J1','F2') else ('new' if int(m)>6 or name=='SelfCurrent' else 'ref')
        programs[name]=(int(m),Path(app).resolve(),kind)
    matrix=json.loads((stream/'cases.json').read_text())
    cases=[a for a in matrix if a['scope']==scope or (scope=='pilot' and a['scope']=='main' and a['case'].endswith(('q22','q32')))]
    assert len(cases)==dict(main=8,hold=8,history=8,pilot=4,complex=2,stability=8)[scope]
    for a in cases:
        for m,app,k in programs.values():
            assert a[str(m)]==sha(stream/a['case']/f'v{m}.bin')
    meta=dict(cpu=core,cycles=cycles,scope=scope,revision=cases[0]['revision'],inputs=sha(stream/'cases.json'),
              hashes={k:sha(v[1]) for k,v in programs.items()},mode={k:v[0] for k,v in programs.items()})
    output.mkdir(exist_ok=False,parents=True)
    (output/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    def bench(key,a):
        m,exe,k=programs[key]
        return run(exe,stream/a['case']/f'v{m}.bin',m,a,k)
    labels=list(programs)
    for k in labels:bench(k,cases[-1])
    with (output/'time.csv').open('w') as fp:
        w=None
        for cycle in range(cycles):
            sums=collections.Counter()
            for j in (range(len(cases)) if cycle%2==0 else reversed(range(len(cases)))):
                a=cases[j];q=(j+cycle)%len(labels)
                order=labels[q:]+labels[:q]
                if (cycle//len(labels))%2:order.reverse()
                for i,k in enumerate(order):
                    z=bench(k,a)
                    data=dict(cycle=cycle,case=a['case'],frames=a['frames'],position=i,method=k,**z)
                    if w==None:w=csv.DictWriter(fp,fieldnames=list(data),lineterminator='\n');w.writeheader()
                    w.writerow(data);sums[k]+=z['cpu_s']
                fp.flush()
            print(time.strftime('%T'),scope,cycle+1,' '.join(f"{k} {sums[k]:.3f}/{100*sums[k]/sums['Current']:.2f}" for k in labels),flush=True)
    assert meta['hashes']=={k:sha(v[1]) for k,v in programs.items()}
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    x=sys.argv
    if x[1]=='prepare':prepare(Path(x[2]),x[3],x[4],Path(x[5]),x[6:])
    elif x[1]=='run':timed(Path(x[2]),Path(x[3]),x[4],int(x[5]),x[6:])
    else:raise ValueError(x[1])
