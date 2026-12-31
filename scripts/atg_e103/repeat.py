from group103 import *
from dag103 import collect
root=R/'Repeat';ref=R/'Width/h5q3';f=root/'raw'
if not f.exists():f.parent.mkdir(exist_ok=True);f.symlink_to(ref,target_is_directory=True)
write(root/'widths',' '.join(map(str,json.loads((R/'Width/budget.json').read_text())['h5q3']['sizes']))+'\n')
compile_cpp('repeat',['-DARITY=5'])
subprocess.run([R/'repeat',R,'Repeat'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
methods=['raw','m7','m8','m9','m10','m11']
for m in methods:collect(root/m,R/'map/Repeat'/m)
seal('Repeat',[(m,2,0x6400+i)for i,m in enumerate(methods)],dict(source=sha(T/'repeat.h')))
replay('Repeat')

