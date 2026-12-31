from hub import *
def train():
    root=R/'U2'
    files=json.loads((R/'dictionary/identity.json').read_text())
    assert len(files)==60 and all(sha(R/'dictionary'/path)==val for path,val in files.items())
    spec=dict(fit=FITTING,dev=DEV,assessment=PRIMARY,check=CHECK,files={x:sha(T/x)for x in ['boundfit.h','dictfit.py','boundfit.cpp']},dictionary=sha(R/'dictionary/identity.json'),profiles=['wide','cap','thin','edge'],markers=[hex(0x6c01+i)for i in range(4)])
    if (root/'fixed.json').exists():assert json.loads((root/'fixed.json').read_text())==spec
    write(root/'fixed.json',json.dumps(spec,indent=2));sync()
    compile_cpp('boundfit')
    subprocess.run(['taskset','-c','6-11',R/'boundfit',R,'U2'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
    files=sorted(root.glob('*/*.bound'))
    assert len(files)==80
    write(root/'weights.json',json.dumps({str(f.relative_to(root)):sha(f)for f in files},indent=1));sync()
    print('U2 frozen',flush=True)
if __name__=='__main__':train()
