from reach import *
p=R/'Burst';p.mkdir(exist_ok=True)
for name in ['priceburst','burst_replay']:compile_cpp(name)
out=p/'measured.part'
with out.open('w')as f:subprocess.run([R/'priceburst',R,','.join(FITTING)],stdout=f,check=True)
out.rename(p/'measured.csv');sync()
