from rates102 import *
def trial():
    a=R/'T0';a.mkdir(exist_ok=True)
    paths=[('e2',8),('static',0),('tent',1),('quadratic',2),('sharp',3),('tent_adapt',9),('silenced',16),('silenced_adapt',24),('blind_tent',17),('fast',32),('slow',64),('uniform_mix',128),('fast_alone',288),('slow_alone',320),('uniform_alone',384),('cur',256)]
    for name,k in paths:
        v=a/name
        if not v.exists():v.symlink_to(R1/'E/carry',target_is_directory=True)
    write(a/'spec.json',json.dumps(dict(paths=paths,reference=sha(R1/'E/weights.json'),fit=FITTING,dev=DEV,screen=PRIMARY,check=CHECK),indent=1))
    write(a/'order.txt',''.join(f'{m} {k}\n'for m,k in paths))
    compile_cpp('diagnose')
    for p,group in [('dev',DEV),('ce',PRIMARY)]:
        subprocess.run([R/'diagnose',R,','.join(group),'T0'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,f in sources(group):
            for i in range(n):
                assert sha(a/'streams/e2'/k/f'{i}.rbsp')==sha(R1/'E/streams/carry'/k/f'{i}.rbsp')
                assert sha(a/'streams/cur'/k/f'{i}.rbsp')==sha(f/f'{i}.rbsp')
        study([(m,f'T0/streams/{m}',0x7602 if m=='e2'else 0x7900+i)for i,(m,t) in enumerate(paths)if m!='cur'],'T0/'+p,[k for k,h in sets.items()if set(h)==set(group)],keep=False)
    print('T0 checked');sync()
if __name__=='__main__':trial()
