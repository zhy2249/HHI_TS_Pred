from reach import *
a=R/'Epoch'
write(a/'spec.json',json.dumps(dict(inputs={s:sha(T/s)for s in ['clock_fit.cpp','basis102.h','tick.h']},source='same E10.1 training windows',age=192,recency_high=7)))
compile_cpp('clock_fit')
subprocess.run([R/'clock_fit',R,'Epoch'],check=True,env=dict(clean(),OMP_NUM_THREADS='3'))
for n,m in [('lite','micro'),('turn','main'),('blocks','main')]:
    if not(a/n).exists():(a/n).symlink_to(a/m,target_is_directory=True)
modes=[('main',2),('micro',2),('early',2),('lane',2),('fixed',2),('lite',0),('turn',1),('blocks',0)]
seal('Epoch',[(n,h,0x5901+j)for j,(n,h) in enumerate(modes)])
replay('Epoch')

