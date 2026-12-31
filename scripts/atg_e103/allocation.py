from common103 import *
library=['Visible/v4','Visible/v0','Visible/v1','Renew/r7','Flow/d12','Flow/d18','Flow/d26','Flow/dmini','Strict/s0','Strict/s2','Strict/s4','Strict/s5','Strict/s7','Strict/s8']
if __name__=='__main__':
    root=R/'Allocation';root.mkdir(exist_ok=True)
    compile_cpp('allocation')
    for i,model in enumerate(library):
        f=root/f'l{i}.csv'
        if not f.is_file():
            subprocess.run([R/'allocation',R,','.join(FITTING+DEV),model,f'Allocation/l{i}.part'],check=True,env=dict(clean(),OMP_NUM_THREADS='3'))
            f.with_suffix('.part').replace(f)
            print(i,model,len(rows(f)));sync()
    write(root/'inputs.json',json.dumps(dict(paths=library,source=sha(T/'allocation.cpp'),prices={m:sha(root/f'l{i}.csv')for i,m in enumerate(library)}),indent=1))
    sync()
