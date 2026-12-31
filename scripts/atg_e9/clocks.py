"""Same-core CPU clocks with verified inputs, marker and output at every repetition."""
from foundation import *
import time,statistics as st
def sample(arch,exe,mode,k,ref,app):
    raw=exe/'DecoderApp';expected=sha(raw)
    if arch=='Current':f=ref/'input.bin'
    elif arch=='E85-M':f=r/'rows'/k/'stream.bin'
    else:f=r/arch/k/'stream.bin'
    z=subprocess.run([raw,'-b',f],env=clean(),capture_output=True,cwd=r)
    log=(z.stdout+z.stderr).decode(errors='replace')
    md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',log)
    assert z.returncode==0 and md==json.loads((ref/'ready.json').read_text())['md5']and 'SIMD=AVX2'in log,(k,log[-360:])
    if arch=='E85-M':
        assert 'ATG E8.5 SPS profile=5'in log and 'revision=CP3'in log
    elif arch!='Current':
        assert f'ATG E9 SPS profile={mode}\n'in log and f'ATG E8.1 SPS mode={11+mode}\n'in log,(k,log[:500])
    return dict(case=k,method=app,program=expected,stream=sha(f),md5=len(md),cpu=float(re.search(r'Total Time:\s+([0-9.]+) sec',log)[1]))
def clocks(stage,keys,roster,n):
    path=r/'clocks'/stage;path.mkdir(parents=True,exist_ok=True)
    assert len(os.sched_getaffinity(0))==1
    cases=bycase();models=list(roster.keys());measure=[];ids={}
    for name in models:
        z=sample(*roster[name],keys[0],cases[keys[0]][2],name)
        ids[name]=z['program']
    plan=dict(cpu=sorted(os.sched_getaffinity(0)),cases=keys,repeats=n,programs=ids,boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    meta=path/'meta.json'
    if meta.exists():assert json.loads(meta.read_text())==plan
    else:meta.write_text(json.dumps(plan,indent=2))
    for cycle in range(n):
        stats=Counter()
        for j in (reversed(range(len(keys)))if cycle%2 else range(len(keys))):
            k=keys[j];order=(cycle+j)%len(models)
            for p,name in enumerate(models[order:]+models[:order]):
                v=sample(*roster[name],k,cases[k][2],name)
                assert v['program']==ids[name]
                stats[name]+=v['cpu']
                measure.append(dict(cycle=cycle,pos=p,**v))
        print(time.asctime(),cycle,[(kk,round(x,3),round(100*x/stats['Current'],3))for kk,x in stats.items()],flush=True)
        save(path/'all.csv',measure)
        with (path/'all.csv').open('rb')as fp:os.fsync(fp.fileno())
    totals=Counter();per=[]
    for k in keys:
        val={name:[v['cpu']for v in measure if v['case']==k and v['method']==name]for name in models}
        for name in models:
            a=val[name];sec=st.median(a)
            assert len(a)==n and len(set(v['pos']for v in measure if v['case']==k and v['method']==name))==min(n,len(models))
            totals[name]+=sec
            per.append(dict(case=k,method=name,repeats=n,median_cpu=sec,lo=min(a),hi=max(a),pct_Current=100*sec/st.median(val['Current']),pct_M=100*sec/st.median(val['E85-M'])))
    save(path/'points.csv',per)
    results=[dict(method=h,seconds=totals[h],pct_Current=100*totals[h]/totals['Current'],pct_M=100*totals[h]/totals['E85-M'],peak=max(v['pct_Current']for v in per if v['method']==h))for h in models]
    save(path/'means.csv',results)
    for v in results:print(v,flush=True)
from collections import Counter
pilot=['lowdelay_RaceHorsesC_s224_f3_q22','lowdelay_FourPeople_s512_f3_q32','lowdelay_BasketballDrive_s192_f3_q27','lowdelay_Cactus_s96_f3_q37']
roster={'Current':('Current',src,0),'E85-M':('E85-M',m,0)}
if __name__=='__main__':
    assert __debug__
    stage=sys.argv[1]
    if stage.startswith('s1'):
        d=r/'versions/S1'
        roster.update({'S1-full':('s1_full',d,2),'S1-med':('s1_med',d,3),'S1-lite':('s1_lite',d,4)})
        clocks(stage,pilot,roster,len(roster))
    if stage.startswith('r0'):
        roster.update({'R0':('R0',r/'versions/R0',1)})
        clocks(stage,pilot,roster,len(roster))
