from group103 import *
def plans():
    root=R/'Width';root.mkdir(exist_ok=True)
    targets={}
    priority=list(map(int,rows(R2/'Useful/frontier.csv')[-2]['profile'].split()))
    assert sum(priority)==286
    for width in [5,6,4]:
        dest=R/f'W{width}fit';dest.mkdir(exist_ok=True)
        tab=[[0]*20 for _ in range(5)]
        for b in [2,3,4]:
            if width==4 and b!=4:continue
            k=min(335, (8192-288)//(3*width+2+((1<<width)*b//8)))
            cnt=[2]*20
            while sum(cnt)<k:
                t=max(range(20),key=lambda i:priority[i]/(cnt[i]+.5))
                cnt[t]+=1
            assert max(cnt)<=48
            name=f'h{width}q{b}';tab[b]=cnt
            targets[name]=dict(tables=k,arity=width,bits=b,bytes=288+k*(3*width+2+((1<<width)*b//8)),sizes=cnt)
            print(name,targets[name],flush=True)
        write(dest/'widths',''.join(' '.join(map(str,q))+'\n'for q in tab))
        exe='width'+str(width)
        shutil.copyfile(T/'width.cpp',T/(exe+'.cpp'))
        compile_cpp(exe,['-DARITY='+str(width)])
        if not all((dest/f'bits{b}/19.code').exists() and len(list((dest/f'bits{b}').glob('*.code')))==20 for b in range(2,5)if tab[b][0]):
            subprocess.run([R/exe,R,dest.name],check=True,env=dict(clean(),OMP_NUM_THREADS='4'))
        for b in range(2,5):
            if not tab[b][0]:continue
            dst=root/f'h{width}q{b}'
            if not dst.exists():dst.symlink_to(dest/f'bits{b}',target_is_directory=True)
        sync()
    write(root/'budget.json',json.dumps(targets,indent=2))
    seal('Width',[(v,2,0x6101+i)for i,v in enumerate(targets)],dict(templates=sha(T/'fit103.h'),design=sha(T/'width103.py')))
    replay('Width')
if __name__=='__main__':plans()
