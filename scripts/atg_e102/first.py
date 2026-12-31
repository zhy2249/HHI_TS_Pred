from common102 import *
root=R/'Trial'
def run():
    spec=dict(methods=['all','dense','halves','thin','index','struct'],ids=[0x5201+i for i in range(6)],fit=FITTING,dev=DEV,screen=PRIMARY,check=CHECK,source={f:sha(T/f)for f in ['lattice_fit.cpp','link102.h']},teacher=sha(R1/'traildict/identity.json'))
    files=json.loads((R1/'traildict/identity.json').read_text())
    assert all(sha(R1/'traildict'/f)==v for f,v in files.items())
    if not (R/'expert').exists():
        for f,v in files.items():
            if f.endswith(('.tests','.f32')):
                dst=R/'expert'/f;dst.parent.mkdir(exist_ok=True)
                shutil.copyfile(R1/'traildict'/f,dst)
    for f in files:
        if f.endswith(('.tests','.f32')):assert sha(R/'expert'/f)==files[f]
    write(root/'spec.json',json.dumps(spec,indent=1));sync()
    compile_cpp('lattice_fit');subprocess.run([R/'lattice_fit',R,'Trial'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
    write(root/'weights.json',json.dumps({f'{m}/{g}.code':sha(root/m/f'{g}.code')for m in spec['methods']for g in range(20)},indent=1))
    print('frozen');sync()
if __name__=='__main__':run()
