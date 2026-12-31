from metricscv import *
def display(n,d=4):
 return f'{float(n):+.{d}f}%'
def pr(n):
 return f'{float(n):.2f}%'
def table(head,b):
 return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [head,['---']*len(head),*b])
def brief():
 out=[]
 for c in ('LB','RA'):
    titles=sorted({z['title']for z in data.values()if z['cfg']==c})
    for g in tags:
        co=[]
        for t in titles:
            a=[]
            for b in ('held','M1'):
                try:a.append(result(g,c,t,b)[1]['bd_611_pct'])
                except FileNotFoundError:break
            if len(a)==2:co.append((t,*a))
        if len(co)!=len(titles):continue
        for x in ('I','II','union'):
            zz=[r for r in co if x=='union'or membership[r[0]]==x];held=st.mean(v for t,v,o in zz);base=st.mean(o for t,v,o in zz)
            print(c,g,x,len(zz),display(held),display(base),pr(100*held/base))
def organize():
 audit()
 sr=csvread(F/'summary.csv');curves=csvread(F/'curves.csv');qp=csvread(F/'qp.csv');a=csvread(F/'points.csv')
 assert len(sr)==30 and len(curves)==108 and len(qp)==432 and len(a)==432
 assert len({(s['group'],s['case'])for s in a if s['method']=='held'})==144
 assert all(v['anchor_psnr_'+c+'_db']==v['test_psnr_'+c+'_db']for v in a for c in 'yuv')
 for s in a:
    if s['method']=='held':
        assert s['fit']!=s['member'] and s['sequence'] not in groups[s['fit']] and int(s['qp']) in old.qps
    if s['method']=='inside':assert s['fit']==s['member']
    assert int(s['hashes'])==int(s['frames'])
    assert int(s['id_bits'])==(0 if s['method']=='M1'else 64*(1+(int(s['ip'])==32)))
 assert len({s['recon']for s in a})==48
 assert len([s for s in a if s['method']=='held' and float(s['delta_rate_pct'])<0])<=144
 assert all(float(s['max_vba_gap_pp'])<1e-8 and s['status']=='complete'for s in curves)
 assert all(s['status']=='calculated'for s in qp)
 tables=[];joint=[]
 for cfg in ('LB','RA'):
    for g in ('1','2','3'):
        q=next(s for s in sr if s['config']==cfg and s['group']==g and s['slice']=='union')
        for f in ('I','II','union','C','E'):
            r=next(s for s in sr if s['config']==cfg and s['group']==g and s['slice']==f)
            u=[t for t in curves if t['method']=='held'and t['group']==g and t['config']==cfg and (f=='union'or t['member']==f or t['category']==f)]
            assert len(u)==int(r['n_titles'])
            for term in terms:
                assert abs(float(r['held_'+term])-st.mean(float(v[term])for v in u))<1e-12
            tables.append(r)
        for title in sorted({s['sequence']for s in curves if s['config']==cfg}):
            m={s['method']:s for s in curves if s['config']==cfg and s['group']==g and s['sequence']==title}
            h=m['held']
            joint.append(dict(config=cfg,category=h['category'],sequence=title,member=h['member'],train=h['fit'],group=g,algorithm=tags[int(g)],**{k:float(h[k])for k in terms},M1=float(m['M1']['bd_611_pct']),inside=float(m['inside']['bd_611_pct']),gap_pp=float(h['bd_611_pct'])-float(m['inside']['bd_611_pct']),direct_vs_inside_pct=float(h['direct_inside_pct']),direct_vs_M1_pct=float(h['direct_m1_pct']),recovery_pct=float(h['recovery_pct'])))
        chk=[s for s in joint if s['config']==cfg and s['group']==g]
        assert abs(avg(chk,'bd_611_pct')/avg(chk,'M1')*100-float(q['recovery_pct']))<1.e-10
        print(cfg,g,'worst vs M1',max(chk,key=lambda r:r['direct_vs_M1_pct'])['sequence'],'largest vs inside',max(chk,key=lambda r:r['gap_pp'])['sequence'], 'positive cost points',[(r['sequence'],r['qp'])for r in a if r['config']==cfg and r['group']==g and r['method']=='held'and float(r['delta_rate_pct'])>=0])
 write(F/'comparison.csv',joint)
 qsum=[]
 for cfg,g,kind,qpval in itertools.product(('LB','RA'),('1','2','3'),('held','inside','M1'),map(str,old.qps)):
    pts=[x for x in a if (x['group'],x['config'],x['method'],x['qp'])==(g,cfg,kind,qpval)]
    dec=[x for x in qp if (x['group'],x['config'],x['method'],x['qp'])==(g,cfg,kind,qpval)]
    assert len(pts)==len(dec)==(7 if cfg=='LB'else 5)
    qsum.append(dict(config=cfg,group=g,method=kind,qp=qpval,curves=len(dec),mean_rate_delta_pct=st.mean(float(r['delta_rate_pct'])for r in pts),**{k:st.mean(float(r[k])for r in dec)for k in terms}))
 write(F/'qp_summary.csv',qsum)
 catalog=[]
 for g in tags:
    for fit in ('M1','I','II'):
        e,dec,id,tag=inputs(fit,g)
        modes=('M1',) if fit=='M1' else ('held','inside')
        for mode in modes:
            pts=[i for i in a if i['group']==str(g) and i['fit']==fit and i['method']==mode]
            assert len(pts)==(48 if fit=='M1'else 24)
            catalog.append(dict(method=mode,group=g,algorithm=tags[g],fit=fit,evaluation=pts[0]['member']if fit!='M1'else'both',identity=f'{id:04X}',tag=f'{tag:016X}'if tag else'original',parameters=sha(orig)if fit=='M1'else sha(F/f'models/{fit}/E10ModelWeights.inl'),decoder=sha(dec),writer=sha(e),anchor=locked()['anchor'],source='streams/'+mode+'/'+str(g)+'/{case}/ok.json',points=len(pts),frames=sum(int(i['frames'])for i in pts),status='complete'))
 write(F/'catalog.csv',catalog)
 return joint,sr
if __name__=='__main__':
 if 'final'in sys.argv:organize()
 else:brief()
