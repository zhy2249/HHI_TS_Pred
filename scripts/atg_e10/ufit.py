from hub import *
def go():
    A=R/'U1';B=R/'A0/PHSFAKVRM'
    guide=json.loads((R/'A0/weights.json').read_text())
    assert all(guide['PHSFAKVRM/'+q.name]==sha(q)for q in B.glob('*.trees'))
    frozen=json.dumps(dict(fit=FITTING,dev=DEV,assessment=PRIMARY,check=CHECK,train=sha(T/'fit_fsm.cpp'),inputs=[sha(B/f'{g}.trees')for g in range(20)],profiles=['flat','orbit','short','fold'],markers=['0x6b01','0x6b02','0x6b03','0x6b04']),indent=1)
    if (A/'fixed.json').exists():assert (A/'fixed.json').read_text()==frozen
    write(A/'fixed.json',frozen)
    compile_cpp('fit_fsm')
    sync()
    subprocess.run([R/'fit_fsm',R,'U1','A0/PHSFAKVRM'],check=True,env=dict(clean(),OMP_NUM_THREADS='4'))
    z=sorted(A.glob('*/*.fsm'));assert len(z)==80
    write(A/'weights.json',json.dumps({str(x.relative_to(A)):sha(x)for x in z},indent=1));sync()
    print('U1 frozen')
if __name__=='__main__':go()
