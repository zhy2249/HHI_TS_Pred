from group103 import *
from dag103 import collect
root=R/'Catalog';ref=R/'Width/h5q3';f=root/'raw'
if not f.exists():f.parent.mkdir(exist_ok=True);f.symlink_to(ref,target_is_directory=True)
write(root/'widths',' '.join(map(str,json.loads((R/'Width/budget.json').read_text())['h5q3']['sizes']))+'\n')
compile_cpp('catalog',['-DARITY=5'])
subprocess.run([R/'catalog',R,'Catalog'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
methods=['raw','m1','m2','m3','m4','m6','m7','m8']
for m in methods:collect(root/m,R/'map'/m)
seal('Catalog',[(m,2,0x6200+i)for i,m in enumerate(methods)],dict(source=sha(T/'catalog.h')))
replay('Catalog')
