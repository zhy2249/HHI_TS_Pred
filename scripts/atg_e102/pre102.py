from core102 import *
import tempfile
for _ in range(240):
    if (R/'fromzip/reencode.json').exists():break
    time.sleep(2)
assert (R/'fromzip/reencode.json').is_file()
os.sched_setaffinity(0,{10})
from final102 import clocks
clocks(['pilot','matched','stress'])
import portable102 as v
with tempfile.TemporaryDirectory(dir=R)as folder:
    # Non-timing preflight, reports and model dimensions.
    p=P(folder);v.P=p
    extra=[v.sets(top,label) for label in ['primary','ClassB','compare']]
    extra.append(v.sets(fin,'native'))
    print('main table verification',extra,flush=True)
    for z in rows(top/'registry.csv'):
        name=z['version'];dest=p/'models'/name;dest.mkdir(parents=True)
        for ext in ['rom','tight']:(dest/('weights.'+ext)).symlink_to(R/'rom'/(name+'.'+ext))
        if name=='W1':(dest/'prefix.txt').symlink_to(R/name/'prefix.txt')
        for i in range(20):
            c=str(i)+'.code';(dest/c).symlink_to(R/z['phase']/z['model']/c)
        v.rom(name,z,next(m for m in rows(top/'rom/summary.csv')if m['version']==name))
    print('16 model layouts verified')
    for label in phases:
        print(label,v.sets(trial/label,''),flush=True)
print('preflight ok')
