from orbit11 import *
def make(phase,specs,base):
    root=R/phase;root.mkdir(exist_ok=True)
    for loc,to in [('fit',R4/'quad/fit'),('trail',R4/'trail')]:
        if not (R/loc).exists():(R/loc).symlink_to(to,target_is_directory=True)
        assert (R/loc).resolve()==to
    lines=[]
    for name,mode,l,n,p in specs:
        assert len(n)==len(p)==20 and all(0<=y<=x<=48 for x,y in zip(n,p))
        lines.append(name+' '+str(mode)+' '+str(l)+' '+' '.join(f'{k} {h}'for k,h in zip(n,p))+'\n')
        write(root/name/'rules',' '.join(map(str,p+[0]*20))+'\n')
    write(root/'assign',''.join(lines))
    compile_cpp('decision11',['-DARITY=5'])
    subprocess.run([R/'decision11',R,phase],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    for name,_,_,n,_ in specs:
        for i in range(20):assert len(list(decode(root/name/f'{i}.code')))==n[i]
    seal(phase,[(s[0],4,base+j)for j,s in enumerate(specs)],dict(features=sha(T/'source11.h'),spatial=sha(T/'E11Graph.h'),fit=sha(T/'decision11.h'),targets=sha(root/'assign')))
    replay(phase)

if __name__=='__main__':
    os.nice(8)
    # Explicit decision exposure vs suppressed bit feedback. The reduced engine disallows per-family last-bin state.
    full=[48,34,32,20,24,28,20,22,6,28,42,11,15,40,31,15,10,16,14,16]
    lean=[36,20,19,10,15,14,10,12,3,17,22,4,7,17,15,10,7,8,5,6]
    small=[23,15,12,8,10,11,7,6,2,10,14,3,0,6,9,4,3,5,2,4]
    make('State',[('evidence',60,0,full,full),('confidence',61,6,lean,small),('restricted',63,6,lean,small)],0x8211)

