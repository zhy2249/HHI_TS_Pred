from book import *
from native import roster
part='Study'
sub=M/part
def timings(tag):
    tmp=R/tag/'clock_ce';a=rows(tmp/'clock.csv');v=rows(tmp/'means.csv');out=[]
    assert len(a)==336 and len(v)==6
    ids={(x['case'],x['method'],x['round']):x for x in a}
    assert len(ids)==336 and all(x['md5']==x['frames']=='32'and x['cpu_id']=='4'for x in a)
    seen={x['case']:x for x in rows(R/'cases.csv')if x['scope']in PRIMARY}
    for name in [x['method']for x in v]:
        for f in ['overall']+TITLES+['C','E','22','27','32','37']+list(seen):
            cases=[k for k,u in seen.items()if f=='overall'or f in [k,u['title'],u['category'],u['qp']]]
            aa,bb=[],[]
            for m in ['Current',name]:
                total=[]
                for rnd in ('0','1'):
                    vs=[ids[k,m,rnd]for k in cases]
                    for x in vs:assert int(x['slot'])+int(ids[x['case'],m,'1'if rnd=='0'else'0']['slot'])==5
                    total.append(sum(float(x['cpu'])for x in vs))
                if m=='Current':aa=total
                bb=total
            out.append(dict(tag=tag,method=name,set=f,points=len(cases),ref_s=sum(aa),test_s=sum(bb),ratio_pct=sum(bb)*100/sum(aa),first=bb[0]*100/aa[0],second=bb[1]*100/aa[1]))
    for z in v:assert abs(float(z['rel'])-next(x['ratio_pct']for x in out if x['method']==z['method']and x['set']=='overall'))<1e-7
    dump(sub/f'{tag}_time.csv',out)
    files(part,R/tag,tag+'_',['clock_ce/clock.csv','clock_ce/means.csv','sizes.csv'])
    files(part,R/'versions'/tag,tag+'_',['identity.json'])
    return out
def compare():
    tables={}
    for label,path,select in [('A0',R/'A0/ce/points.csv',['Current','PHSFAKVRM']),('U3',R/'U3/ce/points.csv',['deep','budget','light','syntax']),('U2',R/'U2/ce/points.csv',['cap','edge']),('U1',R/'U1/ce/points.csv',['flat']),('U3control',R/'U3control/ce/points.csv',['tied','fixed']),('E4',R/'history/points.csv',['E4.1']),('E9',OLD/'docs/experiments/results/atg_e9_20261217/part11/s17_points.csv',['E85-M','s17_cut','Current']),('controls',R/'controls/points.csv',['plain','sum','reverse','floorceil'])]:
        for x in rows(path):
            if x['scope']!='CE32'or x['name']not in select:continue
            k=x['title'],x['name'],int(x['qp'])
            z=tables.get((k[0],'Current',k[2]))
            if z is not None:
                assert all(z[f]==x[f] for f in ('start','frames','psnr_y_db','psnr_u_db','psnr_v_db','case'))
                if k[1]=='Current':assert x['sha256']==z['sha256']
            if k not in tables:tables[k]=x
    results=[];direct=[]
    for a,b in [('Current','s17_cut'),('Current','E85-M'),('Current','E4.1'),('E4.1','deep'),('E85-M','deep'),('s17_cut','deep'),('s17_cut','budget'),('PHSFAKVRM','deep'),('flat','deep'),('cap','deep'),('tied','deep'),('fixed','budget'),('deep','plain'),('deep','sum'),('deep','reverse'),('deep','floorceil')]:
        comp=[curve(tables,t,a,b)for t in TITLES];direct+=comp
        for cat in ('C','E','CE'):
            sub0=[t for t in comp if cat=='CE'or (t['title']in TITLES[:4])==(cat=='C')]
            results.append(dict(reference=a,method=b,category=cat,wins=sum(x['bd_611_pct']<0 for x in sub0),**{f:stat.mean(x[f]for x in sub0)for f in BD}))
    dump(sub/'direct_titles.csv',direct);dump(sub/'direct.csv',results)
    dump(sub/'legacy_points.csv',[{k:v[k]for k in ['case','title','start','frames','qp','name','rate_kbps','bits','file_bits','sha256','psnr_y_db','psnr_u_db','psnr_v_db']}for _,v in tables.items() if v['name']in('E85-M','s17_cut','Current')])
    return results
def groupB():
    files(part,R/'B','B_',['seal.json','decoded.csv','points.csv','curves.csv'])
    z=rows(R/'B/points.csv');assert len(z)==60
    b=[]
    for sc in ['B3','B8']:
        idx={(x['title'],x['name'],int(x['qp'])):x for x in z if x['scope']==sc}
        for m in ('cap','deep','budget','syntax'):
            group=[]
            for title in sorted({k[0]for k in idx}):
                c=curve(idx,title,'Current',m);check(c,next(x for x in rows(R/'B/curves.csv')if x['method']==m and x['title']==title));group.append(c)
            b.append(dict(test=sc,method=m,n=len(group),**{f:stat.mean(y[f]for y in group)for f in BD}))
    dump(sub/'B_means.csv',b)
def test():
    self_test()
    books={};tm={}
    for k in ['U1','U2','U3','U3control','controls']:
        # controls is a single set
        books[k]=combine(k,part,k in ['U2','U3'])
        if k in ('U2','U3'):tm[k]=timings(k)
        if k!='controls':
            pricing(k,part)
            files(part,R/k,k+'_',['weights.json','fixed.json'])
    files(part,R/'U3','U3_',['front.csv','options.csv','selected.csv'])
    files(part,R/'controls','controls_',['support.csv','usage.json'])
    files(part,R,'',['math.txt','leancheck.txt','restore/proof.json'])
    assert 'sorryAx'not in (sub/'leancheck.txt').read_text()
    groupB()
    pairs=compare()
    for x in pairs:
        if x['category']=='CE':print(x['reference'],x['method'],x['wins'],pct(x['bd_611_pct'],5))
    return books,tm,pairs
if __name__=='__main__':test()
