from shared import *
tasks=[('Johnny',64,q)for q in [27,32,37]]
for t,s,q in tasks:
    p=R/'anchors'/f'RA_{t}_s{s}_n33_q{q}'
    if p.is_dir() and not(p/'done.json').exists():
        asid=R/'incomplete'/str(time.time_ns());asid.mkdir(parents=True);p.rename(asid/p.name)
with cf.ThreadPoolExecutor(3)as pool:list(pool.map(fresh,tasks))
