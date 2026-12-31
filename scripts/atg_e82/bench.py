"""E8.2 blind-to-output timing loop. The input manifest is fixed before the first sample."""
from pathlib import Path
import hashlib,os,subprocess,json,re,sys,csv,statistics,time,resource
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def select(data,scope):
    cases=[]
    for point in json.loads((data/'inputs.json').read_text()):
        if point['set']!=scope:continue
        pair=[]
        for m in (0,3):
            obj=point[str(m)]
            p=data/obj['file']
            if sha(p)!=obj['sha256']:raise ValueError('stream mismatch '+str(p))
            pair.append(p)
        cases.append((point['name'],point['md5'],*pair))
    if len(cases)!=(8 if scope=='short' else 4):raise ValueError('manifest size')
    return cases
def measure(exe,path,profile,expected,switch=None,recon=None):
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','E8','HHI_ATG','LD_PRELOAD','GEOM_'))}
    shared = switch is not None and switch >= 10
    if shared:
        switch-=10
        env['HHI_ATG_E82_FGS']='1'
    if switch is not None:env['HHI_ATG_E82']=str(switch)
    args=[str(exe),'-b',str(path)]
    if recon:args+=['-o',str(recon)]
    start=resource.getrusage(resource.RUSAGE_CHILDREN)
    result=subprocess.run(args,env=env,capture_output=True)
    end=resource.getrusage(resource.RUSAGE_CHILDREN)
    s=(result.stdout+result.stderr).decode(errors='replace')
    md5=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)
    check=[f'ATG E8.1 SPS mode={profile}','TS_FIXED_PREDICTOR=current','SIMD=AVX2']
    if switch is not None:check.extend([f'ATG E8.2 decoder compiled=1 requested={switch}',f'ATG E8.2 SPS active={int(profile==3 and switch==1)}'])
    if shared:check.append("ATG E8.2 shared film grain matrix=1")
    if result.returncode or expected!=md5 or not all(k in s for k in check):
        raise RuntimeError((args,check,s[-600:],result.returncode))
    t=float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1])
    return t,(end.ru_utime-start.ru_utime)+(end.ru_stime-start.ru_stime)
def run(data,out,scope,rounds,spec):
    cores=sorted(os.sched_getaffinity(0))
    if len(cores)!=1:raise ValueError('pin this process to one CPU with taskset')
    targets=list(spec)
    cases=select(data,scope)
    out.mkdir(parents=True,exist_ok=True)
    programs={key:[a,b,sha(exe)] for key,(a,b,exe) in spec.items()}
    n=len(targets)
    info=dict(scope=scope,cycles=rounds,logical_cpu=cores[0],manifest=sha(data/'inputs.json'),programs=programs)
    (out/'meta.json').write_text(json.dumps(info,indent=2)+'\n')
    # One uncounted warmup per (method,stream type) before all timed runs.
    name,md,a,b=cases[-1]
    for key,(m,v,p) in spec.items():measure(p,b if m else a,m,md,v)
    with (out/'time.csv').open('w') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['cycle','case','frames','position','method','cpu_s','process_s'])
        times=[]
        for i in range(rounds):
            for j in (range(len(cases)) if i%2==0 else reversed(range(len(cases)))):
                name,md,a,b=cases[j]
                k=(j+i)%n
                order=targets[k:]+targets[:k]
                if (i//n)%2:order=order[::-1]
                for pos,key in enumerate(order):
                    m,v,p=spec[key]
                    t,c=measure(p,b if m else a,m,md,v)
                    times.append((i,name,key,t))
                    w.writerow([i,name,len(md),pos,key,t,round(c,6)])
                fp.flush()
            sums=[sum(statistics.median(x for _,z,k,x in times if z==point[0] and k==key) for point in cases) for key in targets]
            print(time.strftime('%T'),i+1,' '.join(k+' %.3f/%.2f'%(x,x/sums[0]*100) for k,x in zip(targets,sums)),flush=True)
    if {k:sha(p) for k,(_,_,p) in spec.items()}!={k:l[2] for k,l in programs.items()}:raise RuntimeError("program changed")
if __name__=='__main__':
    data,out,scope,cycles,*targets=sys.argv[1:]
    spec={}
    for target in targets:
        tag,m,v,exe=target.split(':',3)
        spec[tag]=(int(m),None if v=='-' else int(v),Path(exe))
    run(Path(data),Path(out),scope,int(cycles),spec)
