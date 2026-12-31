from reach import *
p=R/'Useful';p.mkdir(exist_ok=True)
if not (p/'measured.csv').exists():
    compile_cpp('useful_fit')
    subprocess.run([R/'useful_fit',R,'Useful'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    compile_cpp('charge')
    out=p/'measured.part'
    with out.open('w')as f:subprocess.run([R/'charge',R,','.join(FITTING)],stdout=f,check=True)
    out.rename(p/'measured.csv');sync()

