from cohort import *
def fit():
    out=R/'A'
    arch=dict(methods=['one','pair','exact','lean','pulses','bypass'],fit=FITTING,dev=DEV,assessment=PRIMARY,check=CHECK,code={f:sha(T/f)for f in ['scoreA.cpp','dictionary.py','features.cpp','observe101.py']},dictionary=sha(R/'dictionary/identity.json'),tags=['0x7101','0x7102','0x7103','0x7104','0x7105','0x7106'])
    if (out/'spec.json').exists():assert arch==json.loads((out/'spec.json').read_text())
    write(out/'spec.json',json.dumps(arch,indent=1));sync()
    compile_cpp('scoreA')
    subprocess.run([R/'scoreA',R,'A'],check=True,env=dict(clean(),OMP_NUM_THREADS='4'))
    for i in range(20):
        f=out/'bypass'/f'{i}.code'
        f.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(out/('zero' if i in (12,13)else 'one')/f.name,f)
    weights={f'{m}/{k}.code':sha(out/m/f'{k}.code')for m in arch['methods']for k in range(20)}
    write(out/'weights.json',json.dumps(weights,indent=1));print('training frozen');sync()
if __name__=='__main__':fit()
