"""E8.4 audit and timed decoding of frozen streams, no encoding or scheduling."""
import csv, hashlib, json, os, re, statistics, subprocess, sys, tempfile, time, resource
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

def digest(p):
    z=hashlib.sha256()
    with p.open('rb') as fp:
        for b in iter(lambda:fp.read(1<<20),b''):z.update(b)
    return z.hexdigest()

def save(f,rows):
    f.parent.mkdir(exist_ok=True,parents=True)
    with f.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def clean():
    return {k:v for k,v in os.environ.items() if not k.startswith(('HHI_','TS_','LD_PRELOAD','GEOM_','E82_'))}

def cpu():
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime+u.ru_stime

def decode(base,item,mode,exe,expect,mask=None,out=None,simd=None):
    env=clean()
    if mask!=None:env['HHI_ATG_E84']=str(mask)
    command=[str(exe),'-b',str(base/item['case']/f'v{mode}.bin')]
    if out:command+=['-o',str(out)]
    if simd:command+=['--SIMD='+simd]
    old=cpu()
    z=subprocess.run(command,env=env,capture_output=True)
    full=cpu()-old
    s=(z.stdout+z.stderr).decode(errors='replace')
    keys=['TS_FIXED_PREDICTOR=current','SIMD='+(simd or 'AVX2'),f'ATG E8.1 SPS mode={mode}',
          f'ATG E8.2 SPS active={int(mode in (3,5,6) and expect!="diag")}']
    if mode in (5,6): keys.append(f'ATG E8.3 SPS profile={mode-4}')
    if expect in ('f2','disabled','diag'):
        v=int(mask if mask!=None else (expect=='f2'))
        keys += [f'ATG E8.4 decoder compiled={int(expect!="disabled")} requested={v} implementation=F2 common=off',
                 f'ATG E8.4 SPS active={int(mode==5 and v)}', 'ATG E8.3 decoder compiled=1 source=SPS base=J1']
    elif 'ATG E8.4 decoder' in s:
        raise RuntimeError('old program expected')
    if expect=='j1': keys+=['ATG E8.3 decoder compiled=1 source=SPS implementation=J1']
    md5=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)
    if z.returncode!=0 or md5!=item['ref'] or len(md5)!=item['frames'] or not all(k in s for k in keys):
        raise RuntimeError((command,z.returncode,[k for k in keys if k not in s],s[:525],s[-536:]))
    return dict(cpu_s=float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1]),external_s=round(full,6),
                peak_KiB=int(re.search(r'VmHWM=\s+(\d+)',s)[1]),md5=len(md5))

def sources(base,scope):
    selected=json.loads((base/'cases.json').read_text())
    if scope=='all32':
        selected=sorted((v for v in selected if v['frames']==32),key=lambda v:(v['title'],v['qp']))
    elif scope!='all':selected=[v for v in selected if v['scope']==scope]
    assert len(selected)=={'all':18,'main':8,'history':4,'extra':4,'all32':8}[scope]
    for v in selected:
        for m in (0,1,3,5,6):
            assert digest(base/v['case']/f'v{m}.bin')==v[str(m)]
    return selected

def audit(base,dest,old,new,workers):
    cases=sources(base,'all')
    sig=digest(new)
    def check(a):
        rec=a['rec']
        data=[]
        with tempfile.TemporaryDirectory() as temp:
            tmp=Path(temp)/'check.yuv'
            # Always decode the archived F stream with the archived F decoder.
            decode(base,a,5,old,'j1',out=tmp)
            code=digest(tmp)
            if rec:assert rec==code
            for m in [0,1,3,5,6]:
                tmp.unlink()
                z=decode(base,a,m,new,'f2',out=tmp)
                now=digest(tmp)
                assert code==now
                data.append(dict(scope=a['scope'],case=a['case'],profile=m,frames=a['frames'],md5_ok=z['md5'],
                            input_sha=a[str(m)],j1_rec=code,f2_rec=now,decoder_sha=sig))
        print(a['case'],'OK',flush=True)
        return data
    with ThreadPoolExecutor(workers) as ex:rows=[v for block in ex.map(check,cases) for v in block]
    assert len(rows)==90 and digest(new)==sig
    save(dest/'reconstruction.csv',rows)
    print('verified',len(rows),sum(row['frames'] for row in rows),'pictures')

def measure(base,dest,anchor,j1,new,scope,cycles,study):
    cpu_set=sorted(os.sched_getaffinity(0))
    assert len(cpu_set)==1
    cases=sources(base,scope)
    tests=dict(Current=(0,anchor,'anchor',None),J1=(5,j1,'j1',None),
               F2=(5,new,'f2',None),SelfCurrent=(0,new,'f2',None))
    if study=='control':
        tests.update(OldCurrent=(0,j1,'j1',None),OffF=(5,new,'f2',0))
    elif study=='joint':
        # Same measured binaries, complete QP coverage, no extra candidates.
        pass
    elif study.startswith('solo='):
        tests.update(Solo=(5,Path(study[5:]),'j1',None))
        study='solo'
    elif study!='main':
        raise ValueError(study)
    meta=dict(cpu=cpu_set,scope=scope,cycles=cycles,study=study,hashes={k:digest(x[1]) for k,x in tests.items()},
              mask={k:x[3] for k,x in tests.items()},profile={k:x[0] for k,x in tests.items()},data=digest(base/'cases.json'))
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for v in tests.values():decode(base,cases[-1],*v)
    tags=list(tests)
    with (dest/'time.csv').open('w',newline='') as f:
        writer=None
        for i in range(cycles):
            sample={k:0 for k in tags}
            for n in (range(len(cases)) if i%2==0 else reversed(range(len(cases)))):
                a=cases[n]
                j=(n+i)%len(tags)
                order=tags[j:]+tags[:j]
                if (i//len(tags))%2:order.reverse()
                for pos,tag in enumerate(order):
                    row=dict(cycle=i,case=a['case'],frames=a['frames'],position=pos,method=tag,**decode(base,a,*tests[tag]))
                    sample[tag]+=row['cpu_s']
                    if writer is None:
                        writer=csv.DictWriter(f,fieldnames=list(row),lineterminator='\n')
                        writer.writeheader()
                    writer.writerow(row)
                f.flush()
            print(time.strftime('%T'),scope,i+1,' '.join('%s=%.3f/%.2f'%(k,v,100*v/sample[tags[0]]) for k,v in sample.items()),flush=True)
    assert meta['hashes']=={k:digest(x[1]) for k,x in tests.items()}
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    if sys.argv[1]=='audit':audit(*map(Path,sys.argv[2:6]),int(sys.argv[6]))
    elif sys.argv[1]=='time':measure(*map(Path,sys.argv[2:7]),sys.argv[7],int(sys.argv[8]),sys.argv[9])
    else:raise ValueError('choose audit or time')
