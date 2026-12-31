from measured import *
def compare(k,final=True,folder='shadow'):
    path=R/folder/k
    if final:
        receipt=jsonfile(path/'receipt.json')
        assert receipt['ok']and receipt['hash']==cat[k]['sha256']and receipt['shadow']==sha(path/'shadow.csv')
    rows=list(match(k));costs=read(path/'shadow.csv');x={}
    for i in range(0,len(costs)-4,5):
        r=costs[i:i+5]
        if any(None in z.values()for z in r):
            assert not final;continue
        assert [int(v['mode'])for v in r]==list(range(5))
        idx=int(r[0]['id']);_,h,t,lam,c=rows[idx]
        assert all(int(o['id'])==idx and float(o['lambda'])==lam for o in r)
        ref=((t[:,0]-np.clip(t[:,1]+t[:,2],0,1023)).astype(np.int64)**2).sum()
        assert ref==int(r[0]['raw'])
        x.setdefault(idx,[]).append(tuple([int(r[0]['bif'])]+[int(z[key])for key in ('D','raw')for z in r]))
    found=[];other=[]
    for j,h,t,lam,c in rows:
        if j not in x:continue
        a=x[j]
        unique=set(a)
        vals=np.array(sorted(unique),float)
        d=vals[:,1:6]-vals[:,1:2];raw=vals[:,6:]-vals[:,6:7]
        assert np.max(np.ptp(raw,axis=0))==0
        for m in range(1,5):
            found.append(dict(case=k,id=j,poc=h[0],ctu=c,mode=m,intra=h[8],bif=int(vals[0,0]),repeat=len(a),distinct=len(unique),lam=lam,raw=raw[0,m],eqraw=raw[0,m]/lam,
                  D0=vals[:,1].mean(),D1=vals[:,m+1].mean(),delta=d[:,m].mean(),eq=d[:,m].mean()/lam,lo=d[:,m].min()/lam,hi=d[:,m].max()/lam))
    res=[]
    for mode in range(1,5):
     for key,f in [('all',lambda z:True),('intra',lambda z:z['intra']),('inter',lambda z:not z['intra']),('bif',lambda z:z['bif']),('woBif',lambda z:not z['bif'])]:
        part=[a for a in found if a['mode']==mode and f(a)]
        if not part:continue
        v=lambda key:sum(t[key]for t in part)
        base=int(cat[k]['bits'])
        res.append(dict(case=k,rule=['','R1','zero','one','half'][mode],part=key,blocks=len(part),eligible=len(rows),visits=v('repeat'),conflicts=sum(t['distinct']>1 for t in part),bits=base,
             deltaDraw=v('raw'),ReqRaw=v('eqraw'),GeqRaw=-100*v('eqraw')/base,D0=v('D0'),deltaJ=v('delta'),deltaReq=v('eq'),Geq=-100*v('eq')/base,low=-100*v('hi')/base,high=-100*v('lo')/base,
             wins=sum(t['eq']<0 for t in part),loss=sum(t['eq']>0 for t in part),absEq=sum(abs(t['eq'])for t in part)))
        if key=='all':
           a=res[-1];print(k,mode,len(part),len(rows),a['conflicts'],*[round(a[key],4)for key in ('GeqRaw','Geq','low','high')])
    if final:save(path/'unique.csv',found)
    return res
def prev():
    out=[]
    for k in keys:
        if not k.endswith('37'):continue
        measured=list(match(k));bits=int(cat[k]['bits'])
        for nm,a,m in [('D1',D1/'pixels',7),('Z1',D1.parent/'atg_tq2_search/metric',3)]:
            rows=read(a/k/'sse.csv')
            assert len(rows)==len(measured)
            x=y=z=0
            for v,(i,h,b,lam,c) in zip(rows,measured):
                assert int(v['id'])==i and int(v['x'])==h[1]and int(v['y'])==h[2]and int(v['Q'])==h[5]
                assert int(v['Y0'])==((b[:,0]-np.clip(b[:,1]+b[:,2],0,1023)).astype(np.int64)**2).sum()
                d=int(v['Y'+str(m)])-int(v['Y0']);x+=d;y+=d/lam;z+=d/(.57*2**((h[5]-12.)/3.))
            out.append(dict(case=k,version=nm,n=len(measured),bits=bits,deltaD=x,eq=y,prior=z,G=-100*y/bits,Gprior=-100*z/bits))
    save(R/'legacy.csv',out)
if __name__=='__main__':
    prev()
    finish='check'in sys.argv
    y=sum([compare(k,finish)for k in keys],[])
    if finish:save(R/'impact.csv',y)
