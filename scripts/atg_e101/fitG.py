from metrics101 import *
def run():
    a=R/'G';schedules={'width':'peak','compact':'edge','quick':'fast','limit':'bound'}
    tags=[0x7801,0x7802,0x7803,0x7804,0x7805]
    plans=[]
    for m,key in schedules.items():
        source=R/('B' if key in ('peak','fast')else 'D')/key
        ns=[(source/f'{g}.code').read_text().split()[1]for g in range(20)]
        plans.append(m+' '+' '.join(ns))
    write(a/'layout.txt','\n'.join(plans)+'\n')
    for _ in range(180):
        if (R/'traildict/identity.json').exists():break
        time.sleep(3)
    assert len(json.loads((R/'traildict/identity.json').read_text()))==60
    fixed=dict(methods=[*schedules,'open'],active=[5,5,5,5,0],ids=tags,train=FITTING,development=DEV,main=PRIMARY,extra=CHECK,source={x:sha(T/x)for x in ['scoreG.cpp','probeG.cpp','trail.h','trainsup.cpp','extended.py']},structure=sha(a/'layout.txt'))
    write(a/'spec.json',json.dumps(fixed,indent=1));sync()
    compile_cpp('scoreG')
    subprocess.run(['nice','-n','12','taskset','-c','7,9,11',R/'scoreG',R,a/'layout.txt'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    dest=a/'open'
    if not dest.exists():dest.symlink_to(a/'width',target_is_directory=True)
    hashes={m+f'/{g}.code':sha(a/m/f'{g}.code')for m in fixed['methods']for g in range(20)}
    write(a/'weights.json',json.dumps(hashes,indent=1));sync()
    reprice('G')
def reprice(tag):
    home=R/tag
    spec=json.loads((home/'spec.json').read_text());names=spec['methods']
    for k,h in json.loads((home/'weights.json').read_text()).items():assert sha(home/k)==h
    write(home/'order.txt',''.join(f'{name} {t}\n'for name,t in zip(names,spec['active'])))
    compile_cpp('probeG')
    for label,tags0 in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        subprocess.run(['nice','-n','12','taskset','-c','7,9,11',R/'probeG',R,','.join(tags0),tag],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        study([(name,tag+'/streams/'+name,j)for name,j in zip(names,spec['ids'])],tag+'/'+label,[s for s,group in sets.items()if set(group).issubset(tags0)])
    print('done',flush=True)

if __name__=='__main__':run()


