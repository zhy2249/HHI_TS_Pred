from reach import *
def run():
    base=R/'Arc'
    fixed=dict(inputs=[sha(T/f)for f in ('arc_fit.cpp','basis102.h','tick.h')],development=DEV,hold=CHECK,screen=PRIMARY,source='joint non-temporal E10.1 fit labels',fit=FITTING)
    write(base/'train.json',json.dumps(fixed));sync()
    compile_cpp('arc_fit')
    subprocess.run(['nice','-n','8','taskset','-c','1,3,7,9,10,11',R/'arc_fit',R,'Arc'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    modes=[('ref',2,0x5401),('early',2,0x5402),('late',2,0x5403),('full',1,0x5404),('fixed',0,0x5405)]
    for name in ('full','fixed'):
        if not (base/name).exists():(base/name).symlink_to(base/'ref',target_is_directory=True)
    seal('Arc',modes)
    replay('Arc')
if __name__=='__main__':run()
