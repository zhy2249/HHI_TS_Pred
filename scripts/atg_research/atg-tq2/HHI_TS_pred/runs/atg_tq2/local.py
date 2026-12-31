from common import *
points=[k for k,v in cat.items() if v['scope'] in ('main','hold') and v['qp'] in ('22','37')]
assert len(points)==8
output=R/'cells'
def one(k):
    path=output/k;app=R/'TQ2Local'
    env=source(k)
    record=run(k,app,path,env);record.update(env=env,sha=sha(path/'opportunity.csv'))
    (path/'seal.json').write_text(json.dumps(record))
    print(k,record['frames'],record['sha'][:10],flush=True)
def report():
    out=[]
    for k in points:
        path=output/k;z=read(path/'opportunity.csv');row=cat[k];assert len(z)%9==0
        for family in range(3):
            for j in range(3):
                a=z[family*3+j::9];assert all(int(x['kind'])==family for x in a)
                S=lambda name:sum(float(x[name])for x in a)
                bits=int(row['bits'])
                out.append(dict(case=k,scope=row['scope'],qp=row['qp'],domain=family,mult=(0.5,1.,2.)[j],bits=bits,tu=len(a),n=int(S('num')),wins=sum(float(x['gain'])>1e-7 for x in a),rate=S('rate_delta'),d=int(S('dist_delta')),sign=S('sign_delta'),gain=S('gain'),equiv_pct=S('gain')/bits*100,dom=S('dom_rate'),dom_pct=S('dom_rate')/bits*100))
    save(R/'local.csv',out)
    for m in (.5,1.,2.):
        for family in range(3):
            a=[z for z in out if z['domain']==family and z['mult']==m]
            print(m,family,*(sum(x[j] for x in a)for j in ['tu','n','wins']),*(round(stat.mean(z[j]for z in a),6) for j in ['equiv_pct','dom_pct']),[round(z['equiv_pct'],4) for z in a])
if __name__=='__main__':
    if len(sys.argv)==1:one(points[0])
    if 'all' in sys.argv:
        for p in points:one(p)
        report()
    if 'report' in sys.argv:report()
