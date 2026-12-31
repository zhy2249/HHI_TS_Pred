from records import *
import statistics as st
def avg(x,key):return st.mean(float(q[key]) for q in x)
def groups():
 den={x['case']:int(x['totalBits'])for x in read(Z/'inputs_q.csv')};den.update({x['k']:int(x['bits'])for x in read(Z/'long_pairs.csv')})
 short=read(Z/'phase_all.csv');long=read(Z/'long_envelope.csv');table=[]
 for ds,part,keys in [(short,'short main',main()[:4]),(short,'short transfer',main()[4:]),(short,'all short',main()),(long,'long LB',[q['k']for q in read(Z/'long_pairs.csv') if q['cfg']=='LB']),(long,'long RA',[q['k']for q in read(Z/'long_pairs.csv') if q['cfg']=='RA']),(long,'held LB',[q['k']for q in read(Z/'long_pairs.csv') if q['cfg']=='LB' and q['set']=='eval']),(long,'held RA',[q['k']for q in read(Z/'long_pairs.csv') if q['cfg']=='RA' and q['set']=='eval'])]:
    for label in ['pair','quad','g0_8']:
        sub=[q for q in ds if q['k']in keys and q['label']==label and int(q['K'])==(2 if label!='quad'else 4) and float(q['tilt'])==0 and float(q['tax'])==1 and int(q['cap'])==15]
        assert len(sub)==len(keys)
        table.append(dict(scope=part,label=label,n=len(sub),positive_count=sum(float(q['eff'])>0 for q in sub),net_positive=sum(float(q['flag'])>0 for q in sub),**{k:avg(sub,k)for k in ['eff','flag','first','later','positive','negative']},pooled=np.average([float(q['flag'])for q in sub],weights=[den[q['k']]for q in sub]),min=min(float(q['eff'])for q in sub),max=max(float(q['eff'])for q in sub)))
 write('summary',table)
 for t in table:
    if t['label']=='pair': print(t['scope'],t['positive_count'],t['net_positive'],*[round(t[n],6)for n in ['eff','flag','pooled','min','max']])
def masks():
 rr=read(Z/'masks.csv');r=[]
 for mask in sorted({x['mask']for x in rr}):
    z=[a for a in rr if a['mask']==mask]
    r.append(dict(mask=mask,fit=avg(z[:4],'extra'),transfer=avg(z[4:],'extra'),main_cheap=avg(z[:4],'cheap'),other_cheap=avg(z[4:],'cheap')))
 write('mask_selection',sorted(r,key=lambda x:-x['fit']))
 print('transfer diag best',max(r,key=lambda p:p['transfer']))
def consistency():
 a=read(Z/'long_coverage.csv')
 assert sum(int(x['frames'])for x in a)==837
 b=read(Z/'decomposition.csv');c=read(Z/'phase_all.csv')
 for t in b:
    key=t['label'];n=4 if key=='quad'else 2
    v,=[u for u in c if u['label']==key and u['k']==t['k'] and int(u['K'])==n and float(u['tilt'])==0 and int(u['cap'])==15 and float(u['tax'])==1.]
    assert abs(float(t['gross'])-float(v['eff']))<1.e-8
    assert abs(float(t['fixed'])+float(t['recovered'])-float(t['gross']))<1.e-8
 w=read(Z/'observed_price.csv');print('matched prices',sum(int(x['rows'])for x in w),sum(int(x['unique'])for x in w),sum(round(float(x['eligible']))for x in w))
 u=read(Z/'admission.csv')
 for t in [0,.5,1,2,1e9]:
    v=[z for z in u if z['label']=='pair' and float(z['threshold'])==t]
    print(t,*[round(avg(v,j),6)for j in ['share','rate','lost','per_tu']])
 print('hit pct',[(x,[avg([q for q in u if q['label']=='pair'and float(q['threshold'])==2][a:b],'rate')for a,b in [(0,4),(4,6)]])for x in ['2']])
if __name__=='__main__':groups();masks();consistency()
