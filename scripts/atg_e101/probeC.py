from metrics101 import *
def run():
    root=R/'C'
    cases=[('deep','peak',0),('partial','mid',0),('live','peak',1),('delay','peak',2),('orient','peak',3),('sign','peak',4),('strong','peak',5),('slow','peak',6),('economy','mid',2),('cheap','fast',2)]
    tx=R/'B';tags=[0x7400+i for i in range(len(cases))]
    root.mkdir(exist_ok=True)
    spec=dict(methods=[x[0] for x in cases],plan=cases,ids=tags,base=sha(tx/'weights.json'),inputs={f:sha(T/f)for f in ['adapt101.h','probeC.cpp']})
    write(root/'spec.json',json.dumps(spec,indent=2))
    for name,src,route in cases:
        path=root/name
        if not path.exists():path.symlink_to(tx/src,target_is_directory=True)
    write(root/'order.txt',''.join(f'{m} {route}\n'for m,_,route in cases))
    compile_cpp('probeC')
    for label,tags0 in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        subprocess.run(['taskset','-c','3,7,10,11',R/'probeC',R,','.join(tags0),'C'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        for _,k,n,p in sources(tags0):
            for i in range(n):
                h=f'{k}/{i}.rbsp'
                for m,j in [('deep','peak'),('partial','mid')]:assert sha(root/'streams'/m/h)==sha(tx/'streams'/j/h)
        study([(name,'C/streams/'+name,j)for (name,_,_),j in zip(cases,tags)],'C/'+label,[s for s,group in sets.items()if set(group).issubset(tags0)])
    print('done',flush=True)
if __name__=='__main__':run()
