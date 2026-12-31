from metrics101 import *
def run():
    root=R/'Adapt'
    names=['static','shift','polarity','leaned','sign','pairing','gain']
    tags=[0x7200+i for i in range(7)]
    root.mkdir(exist_ok=True)
    spec=dict(plan=names,ids=tags,base=sha(R/'A/weights.json'),inputs={f:sha(T/f)for f in ['drift.h','probeB.cpp']})
    write(root/'spec.json',json.dumps(spec,indent=2))
    for name in names:
        path=root/name
        if not path.exists():path.symlink_to(R/'A/pair',target_is_directory=True)
    write(root/'order.txt',''.join(f'{m} {i}\n'for i,m in enumerate(names)))
    compile_cpp('probeB')
    for label,tags0 in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        subprocess.run(['taskset','-c','3,7,10,11',R/'probeB',R,','.join(tags0),'Adapt'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        for _,k,n,p in sources(tags0):
            for i in range(n):
                h=f'{k}/{i}.rbsp'
                assert sha(root/'streams/static'/h)==sha(R/'A/streams/pair'/h)
        study([(name,'Adapt/streams/'+name,j)for name,j in zip(names,tags)],'Adapt/'+label,[s for s,group in sets.items()if set(group).issubset(tags0)])
    print('done',flush=True)
if __name__=='__main__':run()
