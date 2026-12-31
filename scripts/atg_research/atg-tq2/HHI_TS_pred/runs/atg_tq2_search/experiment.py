from ref import *
from concurrent.futures import ThreadPoolExecutor
a=jsonfile(R/'basis_plan.json')
cases=a['discovery']+a['control']
def evaluate(k):
    d=R/'metric'/k
    x=run(k,R/'Pixels',d,source(k))
    x.update(sha=sha(d/'sse.csv'))
    (d/'receipt.json').write_text(json.dumps(x,indent=1))
    print(k,x['frames'],x['sha'][:9],flush=True)
def assess():
    rows=[]
    for k in cases:
        p=R/'metric'/k
        info=jsonfile(p/'receipt.json')
        assert sha(p/'sse.csv')==info['sha'] and info['binary']==sha(R/'Pixels') and info['input']==cat[k]['sha256']
        x=read(p/'sse.csv')
        assert len(x)==next(int(q['n']) for q in read(R/'band_tests.csv')if q['case']==k)
        old=R.parent/'atg_tq2_dq/pixels'/k/'sse.csv'
        if old.exists():
            ref=read(old)
            assert len(x)==len(ref) and all(row['Y0']==rr['Y0']for row,rr in zip(x,ref))
        for sub in ['all','first','later']:
            v=[t for t in x if sub=='all'or sub==('first' if t['poc']=='0'else'later')]
            if not v:continue
            y=[sum(int(t['Y'+str(i)])for t in v)for i in range(8)]
            record=dict(case=k,scope=('dev' if k in cases[:4] else 'previous' if k in cases[4:12] else 'additional'),n=len(v),frames=info['frames'],part=sub,sha=info['sha'],**dict(zip(('base','raw','flat','incoming','full','level','phase','both'),y)))
            rows.append(record)
            if sub=='all':print(k,*[round(100*(b/y[0]-1),4)for b in y[1:]])
    save(R/'effects.csv',rows)
    out=[]
    for tag in ['dev','previous','additional','all']:
      for sub in ['all','first','later']:
        v=[x for x in rows if tag in (x['scope'],'all') and x['part']==sub]
        for method in ('raw','flat','incoming','full','level','phase','both'):
            eq=stat.mean(100*(x[method]/x['base']-1)for x in v)
            pool=100*(sum(x[method]for x in v)/sum(x['base']for x in v)-1)
            n=sum(x[method]<x['base']for x in v)
            out.append(dict(scope=tag,part=sub,mode=method,blocks=sum(x['n']for x in v),n=len(v),wins=n,mean=eq,pool=pool))
            if sub=='all':print(tag,method,n,round(eq,5),round(pool,5))
    save(R/'gains.csv',out)
if __name__=='__main__':
    seal=R/'stage.json'
    values=dict(inputs=cases,hash={q:sha(R/q)for q in ('basis_table.h','synthesis.h','projection.h','score.h','Pixels')},tests=['raw','flat','incoming','full','level','phase','both'],type='local fixed decisions, not new stream')
    if seal.exists():assert values==jsonfile(seal)
    else:seal.write_text(json.dumps(values,indent=1))
    if 'collect'in sys.argv:
        with ThreadPoolExecutor(3)as pool:list(pool.map(evaluate,cases))
    assess()
