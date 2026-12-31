from rd6 import *
def calculate():
 raw=csvread('shadow.csv')
 out=[]
 for group in ('dev','hold'):
    keys=dev if group=='dev'else test
    for arm in dict.fromkeys(z['arm']for z in raw):
        items=[z for z in raw if z['role']==group and z['arm']==arm]
        assert len(items)==len(keys)
        weights=['eq','dY','sparse_eq','wide_eq','eq_bits','initial','following','sparse_share','estimated_pair_weight_pct']
        def mean0(a,k):return st.mean(float(r[k])for r in raw if r['arm']==a and r['role']==group)
        out.append(dict(arm=arm,stage=group,**{k:mean0(arm,k)for k in weights},
            marginal=mean0(arm,'eq')-mean0('S2','eq'),over_old=mean0(arm,'eq')-mean0('F5','eq'),
            nonzero_sse_delta_pixels=sum(int(r['gain_pixels'])+int(r['loss_pixels'])for r in items)))
 write(F/'shadow_summary.csv',out)
 cut=[]
 for d in [1,2,4,8]:
    for m in ('pow','ALF','base','constant','mix','pass','nz'):
        sub=[r for r in csvread('compact.csv') if r['action']==m and int(r['cut'])==d]
        cut.append(dict(cut=d,guide=m,covered=st.mean(float(x['work'])for x in sub),mean_eq=st.mean(float(x['combined'])for x in sub),worst=min(float(x['combined'])for x in sub)))
 write(F/'choice.csv',cut)
 rows=[r for r in cut if r['guide']=='pow']
 for r in rows:print(r)
 x=rows[2]
 for r in rows:
    if r['cut']!=4:print('sensitivity',r['cut'],(x['mean_eq']-r['mean_eq'])/(r['covered']-x['covered']))
 for r in out:
    if r['arm'] in ['S1','S2','prefix-only','F5','F3']:print(r['stage'],r['arm'],*['%.6f'%r[t] for t in ('eq','marginal','over_old','sparse_share','initial','following')])
 m=csvread('moments.csv')
 for t in ['S1','S2']: print(t,*[sum(int(r[a])for r in m if r['method']==t)for a in ('zero_norm','saturated','blocks')])
def collapse():
 assert len(csvread('check3.csv'))==6
 row=[]
 for arm in (1,2,3):
    for t in csvread(f'check{arm}.csv'):
        assert t['candidate']==next(z['yhash'] for z in csvread('shadow.csv')if z['case']==t['clip']and z['arm']==('S2'if arm==2 else'S1'))
        assert t['mismatches']=='0'
        row.append(t)
 write(F/'check_all.csv',row)
if __name__=='__main__':calculate();collapse()
