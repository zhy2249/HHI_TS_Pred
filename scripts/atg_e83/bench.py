"""Matched-clock, single-CPU decoder test of the same complete streams with hash verification."""
from pathlib import Path
import hashlib,os,subprocess,re,json,csv,statistics,sys,time
from mark import modes
from streams import sha
def inputs(root,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    for key in ('main','history'):
        for line in (root/(key+'.txt')).read_text().splitlines():
            role,n,f=line.split()
            if key=='history' and int(n.split('_q')[-1]) not in ((22,27) if 'Race' in n else (27,37)):continue
            assert f in ['3','32']
            base=root/'data'/n
            row=dict(scope=key,case=n,frames=int(f),ref=json.loads((base/'ready.json').read_text())['md5'])
            for m in (0,1,3,5,6):
                p=base/'input.bin' if m==0 else root/key/n/modes[m][0]/'trial.bin'
                z=p.read_bytes()
                target=out/n/f'v{m}.bin'
                target.parent.mkdir(exist_ok=True,parents=True)
                target.write_bytes(z)
                row[str(m)]=sha(z)
            rows.append(row)
    (out/'cases.json').write_text(json.dumps(rows,indent=2)+'\n')
def timeone(exe,p,m,ref,fast=True):
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_','LD_PRELOAD','GEOM_'))}
    if not fast:env['HHI_ATG_E82']='0'
    z=subprocess.run([str(exe),'-b',str(p)],capture_output=True,env=env)
    text=(z.stdout+z.stderr).decode(errors='replace')
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',text)
    checks=['SIMD=AVX2','TS_FIXED_PREDICTOR=current',f'ATG E8.1 SPS mode={m}',f'ATG E8.2 SPS active={int(m in (3,5,6) and fast)}']
    if m>4:checks.append(f'ATG E8.3 SPS profile={m-4}')
    if z.returncode or md!=ref or not all(k in text for k in checks):raise RuntimeError((exe,p,z.returncode,checks,text[:330],text[-560:]))
    return float(re.search(r'Total Time:\s+([\d.]+) sec',text)[1]),int(re.search(r'VmHWM=\s+(\d+)',text)[1])
def main(data,out,cohort,cycles,tests):
    cpu=sorted(os.sched_getaffinity(0));assert len(cpu)==1,cpu
    out.mkdir(exist_ok=True,parents=True)
    programs={}
    for text in tests:
        tag,m,e=text.split(':',2)
        programs[tag]=(int(m),Path(e))
    cases=[p for p in json.loads((data/'cases.json').read_text()) if p['scope']==cohort or (cohort=='pilot' and p['scope']=='main' and ('q22' in p['case'] or 'q32' in p['case']))]
    assert len(cases)==(8 if cohort=='main' else 4)
    for a in cases:
        for m,e in programs.values():assert sha((data/a['case']/f'v{m}.bin').read_bytes())==a[str(m)]
    meta=dict(cpu=cpu,scope=cohort,cycles=cycles,hashes={k:sha(e.read_bytes()) for k,(m,e) in programs.items()},data=sha((data/'cases.json').read_bytes()))
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for tag,(m,e) in programs.items():
        timeone(e,data/cases[-1]['case']/f'v{m}.bin',m,cases[-1]['ref'])
    tags=list(programs)
    times=[]
    with (out/'time.csv').open('w') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['cycle','case','frames','position','method','cpu_s','peak_KiB'])
        for i in range(cycles):
            for j in (range(len(cases)) if i%2==0 else reversed(range(len(cases)))):
                a=cases[j];k=(i+j)%len(tags);order=tags[k:]+tags[:k]
                if (i//len(tags))%2:order.reverse()
                for idx,tag in enumerate(order):
                    m,e=programs[tag]
                    s,peak=timeone(e,data/a['case']/f'v{m}.bin',m,a['ref'])
                    w.writerow([i,a['case'],a['frames'],idx,tag,s,peak]);times.append((a['case'],tag,s))
                fp.flush()
            total=[sum(statistics.median(v for p,t,v in times if p==a['case'] and t==tag) for a in cases) for tag in tags]
            print(time.strftime('%T'),i+1,*[f'{m}={s:.4f}/{100*s/total[0]:.2f}' for m,s in zip(tags,total)],flush=True)
    assert meta['hashes']=={k:sha(e.read_bytes()) for k,(m,e) in programs.items()}
if __name__=='__main__':
    if sys.argv[1]=='prepare':inputs(Path(sys.argv[2]),Path(sys.argv[3]))
    else:main(*map(Path,sys.argv[1:3]),sys.argv[3],int(sys.argv[4]),sys.argv[5:])
