"""Measure user+system process time from HHI clock(), for fixed sets in a balanced order."""
import argparse,os,subprocess,re,json,csv,hashlib,statistics,random,sys,time
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cases(r,scope):
    out=[]
    for s in (r/('main.txt' if scope in ('short','dev') else 'archive.txt')).read_text().splitlines():
        _,name,n=s.split()
        q=int(name.split('_q')[-1])
        if scope=='long' and q not in ([22,27] if 'Race' in name else [27,37]):continue
        if scope=='dev' and not (('Race' in name and q==22) or ('Four' in name and q==32)):continue
        p=r/'data'/name
        alt=r/('main' if scope in ('short','dev') else 'extended')/name/'selected/trial.bin'
        out.append((name,int(n),p/'input.bin',alt,json.loads((p/'ready.json').read_text())['md5']))
    return out
def measure(exe,blob,m,ref,extra=None):
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_','E8','GEOM_','LD_PRELOAD'))}
    if extra:env.update(extra)
    a=subprocess.run([str(exe),'-b',str(blob)],env=env,capture_output=True)
    s=(a.stdout+a.stderr).decode(errors='replace')
    md5=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)
    if a.returncode or f'ATG E8.1 SPS mode={m}' not in s or md5!=ref or 'TS_FIXED_PREDICTOR=current' not in s or 'SIMD=AVX2' not in s:
        raise RuntimeError((str(exe),str(blob),a.returncode,len(md5),s[-750:]))
    return float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1])
def run(r,out,scope,rounds,targets):
    cpus=sorted(os.sched_getaffinity(0))
    assert len(cpus)==1,cpus
    c=cases(r,scope)
    out.mkdir(exist_ok=True,parents=True)
    programs={}
    for z in targets:
        tag,selection,p=z.split(':',2)
        assert tag not in programs and selection in ('3','0')
        programs[tag]=(int(selection),Path(p))
    t=list(programs)
    meta=dict(cpu=cpus[0],scope=scope,rounds=rounds,apps={k:[v[0],sha(v[1])] for k,v in programs.items()},
              inputs={name:[n,sha(a),sha(b)] for name,n,a,b,ref in c})
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for tag in t:
        m,p=programs[tag];_,_,a,b,ref=c[-1]
        measure(p,b if m else a,m,ref)
    rows=[]
    with (out/'time.csv').open('w') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['round','case','frames','pos','method','cpu_s'])
        for i in range(rounds):
            for j in (range(len(c)) if i%2==0 else reversed(range(len(c)))):
                name,n,a,b,ref=c[j]
                k=(j+i)%len(t)
                seq=t[k:]+t[:k]
                if (i//len(t))%2:seq=seq[::-1]
                for pos,tag in enumerate(seq):
                    m,p=programs[tag]
                    sec=measure(p,b if m else a,m,ref)
                    w.writerow([i,name,n,pos,tag,sec]);rows.append((i,name,tag,sec))
                fp.flush()
            totals=[sum(statistics.median(x for _,h,m,x in rows if h==key[0] and m==tag) for key in c) for tag in t]
            print(time.strftime('%T'),i+1,' '.join(f'{a}={b:.3f}/{100*b/totals[0]:.2f}' for a,b in zip(t,totals)),flush=True)
if __name__=='__main__':
    root,dest,scope,reps,*targets=sys.argv[1:]
    run(Path(root),Path(dest),scope,int(reps),targets)
