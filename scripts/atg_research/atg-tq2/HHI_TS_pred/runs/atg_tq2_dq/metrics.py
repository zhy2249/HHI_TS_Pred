from decisions import *
def aggregates():
    plan=json.loads((R/'freeze.json').read_text());rows=[];frames=[];points=[]
    for scope in ['fitted','validation']:
        for k in plan[scope]:
            path=R/'pixels'/k
            verify=json.loads((path/'verify.json').read_text());assert sha(path/'sse.csv')==verify['values']
            a=read(path/'sse.csv');assert sum(int(z['K'])for z in a)>0
            for typ in ['all','first','later']:
                b=[z for z in a if typ=='all'or ('first'if int(z['poc'])==0 else 'later')==typ]
                if not len(b):continue
                d=[sum(int(q['Y'+str(i)]) for q in b)for i in range(8)]
                for j,mode in enumerate(['Current','common','level','local','phase','entrance','balance','D1']):
                    frames.append(dict(case=k,split=scope,window=typ,rule=mode,blocks=len(b),unit_blocks=sum(int(z['U'])>0 for z in b),raw_sse=d[0],sse=d[j],sse_pct=100*(d[j]/d[0]-1),
                     win=sum(int(z['Y'+str(j)])<int(z['Y0']) for z in b),loss=sum(int(z['Y'+str(j)])>int(z['Y0'])for z in b)))
                if typ=='all':
                    points.append(dict(case=k,split=scope,tu=len(b),md5=verify['frames'],input=verify['input'],sha=verify['values'],**{str(t):d[j]for j,t in enumerate(['Current','common','level','local','phase','entrance','balance','D1'])}))
        for group in ['all','first','later']:
            for j in ['common','level','local','phase','entrance','balance','D1']:
                x=[z for z in frames if z['split']==scope and z['window']==group and z['rule']==j]
                rows.append(dict(scope=scope,window=group,rule=j,points=len(x),blocks=sum(z['blocks']for z in x),unit=sum(z['unit_blocks']for z in x),wins=sum(z['sse_pct']<0 for z in x),equal_pct=statistics.mean(z['sse_pct']for z in x),pooled_pct=100*(sum(z['sse']for z in x)/sum(z['raw_sse']for z in x)-1)))
    save(R/'sse_detail.csv',frames);save(R/'sse_points.csv',points);save(R/'sse_summary.csv',rows)
    print([(k['rule'],k['wins'],round(k['equal_pct'],5),round(k['pooled_pct'],5)) for k in rows if k['scope']=='validation'and k['window']=='all'])
    print([z for z in rows if z['scope']=='validation' and z['rule']=='D1'])
def phase():
    stats=[];allm=[]
    for k in selected(['main']):
        a=load(k);old,C,base,ideal,cost=work(a,True);bits=int(cat[k]['bits'])
        gain=(base[:,None]-cost).sum(axis=0)
        assert np.all(gain<=1e-7)
        assert np.allclose(cost[:,0],base)
        best=base-ideal
        stats.append(dict(case=k,blocks=len(a),bits=bits,free_bits=best.sum(),free_pct=100*best.sum()/bits,wins=int((best>1e-7).sum()),explicit_net_pct=100*(best.sum()-2*len(a))/bits,self_best=tag(f[gain.argmax()]),self_net_pct=100*gain.max()/bits,refit_pct=100*(old-base).sum()/bits,alternative_pct=100*max(gain[1:])/bits))
        for j,z in enumerate(gain):allm.append(dict(case=k,rule='f'+tag(f[j]),net=z,net_pct=100*z/bits))
    print([(z['case'],z['blocks'],*[round(z[y],5)for y in ['free_pct','explicit_net_pct','alternative_pct']]) for z in stats])
    save(R/'opportunities.csv',stats);save(R/'policies.csv',allm)
def groups():
    rows=[];stats=[]
    for k in selected(['main']):
        b=np.genfromtxt(R/'trial'/(k+'.csv'),delimiter=',',names=True)
        a=np.genfromtxt(R/'free'/(k+'.csv'),delimiter=',',names=True)
        for m in [1,2,3]:
            for subset in ['all','K17']:
                x=b[(b['mode']==m)&(b['mult']==0)]
                if subset=='K17':x=x[x['K']>=17]
                rows.append(dict(case=k,scope=subset,mode=m,n=len(x),K=int(x['K'].sum()),deltaD=x['d'].sum(),win=int(x['win'].sum())))
        for fee in [0,1,2,4]:
            for m in [1,2,3,4,5]:
                y=a[(a['mode']==m)&(a['fee']==fee)]
                stats.append(dict(case=k,fee=fee,slope=y['slope'][0],mode=m,n=len(y),net=y['net'].sum(),cost0=(y['D0']+fee*y['K0']+y['slope']*y['L0']).sum(),deltaD=(y['D']-y['D0']).sum(),deltaN=int((y['K1']-y['K0']).sum())))
    save(R/'fixed.csv',rows);save(R/'freed.csv',stats)
    tab=[]
    for fee in (0,1,2,4):
        for m in range(1,6):
            y=[a for a in stats if a['mode']==m and a['fee']==fee]
            tab.append(dict(fee=fee,mode=m,net_pct=100*sum(q['net'] for q in y)/sum(q['cost0']for q in y)))
    save(R/'freed_summary.csv',tab)
if __name__=='__main__':aggregates();phase();groups()
