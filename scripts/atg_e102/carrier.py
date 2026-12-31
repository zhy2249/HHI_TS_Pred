from reach import *
base=R/'Carrier'
write(base/'fit.json',json.dumps(dict(fit=FITTING,screen=PRIMARY,check=CHECK,code=sha(T/'carrier_fit.cpp'))));sync()
compile_cpp('carrier_fit')
subprocess.run(['nice','-n','8','taskset','-c','1,3,7,9,10,11',R/'carrier_fit',R,'Carrier'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
for k,v in [('frozen','parallel'),('shared','parallel')]:
    if not (base/k).exists():(base/k).symlink_to(base/v,target_is_directory=True)
seal('Carrier',[(m,k,0x5601+j)for j,(m,k)in enumerate([('raw',2),('parallel',2),('matched',2),('linked',2),('frozen',0),('shared',1)])])
replay('Carrier')
