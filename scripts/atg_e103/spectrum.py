from common103 import *
for _ in range(400):
    if (R/'Front/seal.json').exists():break
    time.sleep(1)
z=json.loads((R/'Front/seal.json').read_text())
assert all(sha(R/'Front'/f)==h for f,h in z.items())
compile_cpp('spectrum')
for tag in ['f7','f8','f10']:
    p=R/'Front'/(tag+'.csv')
    if p.exists():continue
    subprocess.run([R/'spectrum',R,','.join(FITTING+DEV),tag,'Front/'+tag+'.partial'],env=dict(clean(),OMP_NUM_THREADS='5'),check=True)
    p.with_suffix('.partial').replace(p);sync()
print('done')
