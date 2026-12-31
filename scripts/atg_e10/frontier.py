from hub import *
lanes=[('deep',21),('budget',10),('light',5),('syntax',None)]
root=R/'U3'
def choose():
    cov=sorted(rows(R/'fit/coverage.csv'),key=lambda x:int(x['g']))
    cap=sum(int(x['seen'])for x in cov)
    F=[(0,0.,())];allcost=[]
    for g,x in enumerate(cov):
        opts=[(0,0.,0)];events=int(x['seen'])
        for n in [2,5,10,18,30]:
            file=root/'store'/str(n)/f'{g}.value'
            depth,num,ell,plain=map(float,file.read_text().split())
            assert depth==n and num==int(x['sample'])
            value=(ell-plain)*events/num
            opts.append((n*events,value,n))
            allcost.append(dict(g=g,seen=events,sample=int(num),depth=n,reads=events*n,price_rel_nats=value))
        cards=sorted((a+x,b+y,steps+(k,))for x,y,k in opts for a,b,steps in F if a+x<=21*cap)
        F=[];last=1e100
        for x,y,s in cards:
            if y<last:
                F.append((x,y,s));last=y
        print('g',g,'remaining',len(F),flush=True)
    dump(root/'options.csv',allcost)
    dump(root/'front.csv',[dict(reads=x,mean=x/cap,price_rel_nats=y,choices=' '.join(map(str,s)))for x,y,s in F])
    chosen=[]
    for key,limit in lanes:
        if limit:
            x,y,s=min((x for x in F if x[0]<=limit*cap),key=lambda x:x[1])
            # discrete primal certificate and supporting Lagrangian lower bound
            lo,hi=0.,1.
            for it in range(60):
                mid=(lo+hi)/2
                cost=sum(min([(0,0)]+[(a['price_rel_nats']+mid*a['reads'],a['reads'])for a in allcost if a['g']==g])[1]for g in range(20))
                if cost<=limit*cap:hi=mid
                else:lo=mid
            dual=sum(min([0]+[a['price_rel_nats']+lo*a['reads']for a in allcost if a['g']==g])for g in range(20))-lo*limit*cap
            assert y>=dual-1e-6
            chosen.append(dict(profile=key,budget=limit,mean=x/cap,price_rel_nats=y,dual=dual,gap=y-dual,choices=' '.join(map(str,s))))
        else:s=['syntax']*20
        for g,n in enumerate(s):
            p=root/key/f'{g}.bound';p.parent.mkdir(parents=True,exist_ok=True)
            if n:shutil.copyfile(root/'store'/str(n)/f'{g}.bound',p)
            else:write(p,'0 6\n')
    dump(root/'selected.csv',chosen)
    for x in chosen:print(x,flush=True)
def run():
    spec=dict(fit=FITTING,dev=DEV,assessment=PRIMARY,check=CHECK,files={x:sha(T/x)for x in ['frontier.cpp','dictfit.py','frontier.py']},dictionary=sha(R/'dictionary/identity.json'),profiles=[a[0]for a in lanes],markers=[hex(0x6d01+i)for i in range(4)],budgets=[a[1]for a in lanes])
    if (root/'fixed.json').exists():assert json.loads((root/'fixed.json').read_text())==spec
    write(root/'fixed.json',json.dumps(spec,indent=2));sync()
    if not all((root/f'store/syntax/{i}.value').exists()for i in range(20)):
        compile_cpp('frontier')
        subprocess.run(['taskset','-c','1,3,9,10,11',R/'frontier',R,'U3'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    choose()
    files=sorted(root.glob('*/*.bound'));assert len(files)==80
    write(root/'weights.json',json.dumps({str(f.relative_to(root)):sha(f)for f in files},indent=1));sync()
    print('U3 frozen',flush=True)
    from bscore import replay
    replay('U3',['dev','ce','extra'])
if __name__=='__main__':run()
