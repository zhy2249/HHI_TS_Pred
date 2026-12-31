from common103 import *
def create():
    for _ in range(240):
        if (R/'timing/pilot/totals.csv').exists():break
        time.sleep(2)
    assert len(rows(R/'timing/pilot/clock.csv'))==32
    compile_cpp('frontfit',['-DARITY=5'])
    subprocess.run([R/'frontfit',R,'Front'],check=True,env=dict(clean(),OMP_NUM_THREADS='5'))
    pool=R/'Front'
    F={str(f.relative_to(pool)):sha(f)for f in pool.rglob('*.code')}
    assert len(F)==3*20*9
    write(pool/'seal.json',json.dumps(F,indent=1));sync()
if __name__=='__main__':create()
