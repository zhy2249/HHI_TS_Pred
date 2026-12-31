from hub import *
from bscore import replay
from export_bound import readmatrix
tag='U3control'
folder=R/tag
spec=dict(profiles=['tied','fixed'],markers=['0x6e01','0x6e02'],address=sha(R/'U3/weights.json'),fit=FITTING,file=sha(T/'refit.cpp'))
write(folder/'fixed.json',json.dumps(spec,indent=2));sync()
compile_cpp('refit')
subprocess.run(['nice','-n','10','taskset','-c','1,3,9,10,11',R/'refit',R,tag],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
files=list(folder.glob('*/*.bound'));assert len(files)==40
write(folder/'weights.json',json.dumps({str(f.relative_to(folder)):sha(f)for f in files},indent=1))
for x,y in zip(['deep','budget'],spec['profiles']):
    for g in range(20):
        a,b=readmatrix('U3',x,g),readmatrix(tag,y,g)
        assert [u[0]for u in a]==[u[0]for u in b] and all(l==0 and h==96 for _,v in b for d,l,h in v)
sync();replay(tag,['dev','ce','extra'])
