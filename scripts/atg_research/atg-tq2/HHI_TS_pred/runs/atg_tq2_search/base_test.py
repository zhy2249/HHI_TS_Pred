from project_cost import *
def table(group,z):
    S=lambda c:float(z[c].sum())
    vals={g:-100*S(g)/S('den')for g in ['base','flat','incoming','full','base_float','flat_float','full_float']}
    return dict(case=group,n=len(z),zeros=int(S('zeros')),active=int(S('active')),den=S('den'),**vals)
def main():
    keys=choices()
    valid=[k for k,z in cat.items() if z['title'] in ('BasketballDrill','KristenAndSara','PartyScene')and z['scope']=='fit'and int(z['qp']) in (27,37)]
    assert len(valid)==6
    plan=dict(version="closed lift trial",reference="video archived by original Current",discovery=keys,control=valid,base_alpha="1/8",threshold="sqrt(2/3)",flat="b=1",incoming="b=(2-a)/2",full="b=axis nearest",source=sha(R/'new_basis.cpp'))
    p=R/'basis_plan.json'
    if p.exists():assert json.loads(p.read_text())==plan
    else:p.write_text(json.dumps(plan,indent=1))
    t=R/'band';t.mkdir(exist_ok=True)
    tables=[];x=[]
    for k in keys+valid:
        dst=t/(k+'.csv')
        if not dst.exists():subprocess.run([R/'test_basis',get(k),dst],check=True)
        z=np.genfromtxt(dst,names=True,delimiter=',')
        x.append(z);a=table(k,z);tables.append(a);print(k,*[round(a[g],5)for g in ['base','flat','incoming','full']],flush=True)
    agg=[];levels=[]
    for scope,q in [('dev',x[:4]),('known',x[4:12]),('control',x[12:])]:
        z=np.hstack(q);a=table(scope,z);print(scope,a)
        agg.append(a)
        for j in range(6,25):
            aa,b,c=[float(z[f'{k}{j}'].sum())for k in 'abc']
            if c>0:levels.append(dict(scope=scope,j=j,observed=int(c),price_inner=aa,norm=b,opt=aa/b if b>1e-11 else 0))
    save(R/'band_tests.csv',tables);save(R/'band_means.csv',agg);save(R/'radii.csv',levels)
if __name__=='__main__':main()
