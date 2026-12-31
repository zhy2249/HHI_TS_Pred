from flow import seal,replay
from common103 import *
def run():
    for _ in range(300):
        if (R/'timing/budget/totals.csv').is_file():break
        time.sleep(2)
    assert (R/'timing/budget/totals.csv').is_file()
    root=R/'Visible'
    program=[];arms=[]
    # Split resource envelopes are frozen before fitting, not chosen on fresh points.
    widths={x['name']:[tuple(map(int,v.split('/'))) for v in x['alloc'].split()]for x in rows(R/'Flow/budget.csv')}
    full=[32,19,19,14,14,16,13,13,4,18,32,7,7,23,22,11,7,9,9,10]
    hi=[16,8,7,5,5,5,4,4,2,8,12,2,0,4,8,4,2,6,4,6]
    assert sum(full)<=304 and all(x>=y for x,y in zip(full,hi))
    widths['point']=list(zip(full,hi))
    widths['cruise']=[(n,min(n,0 if g==12 else int(.67*h+.5)))for g,(n,h)in enumerate(widths['point'])]
    for i,(key,mode,loss)in enumerate([('point',7,0),('point',7,1),('point',7,2),('point',7,3),('point',7,4),('point',8,2),('point',10,2),('cruise',8,2),('d12',7,2),('d18',7,2)]):
        label='v'+str(i);order=widths[key]
        program.append(f'{label} {mode} {loss} '+' '.join(f'{n} {m}' for n,m in order))
        write(root/label/'rules',' '.join(str(m)for n,m in order)+'\n')
        arms.append((label,4,0x6901+i))
    write(root/'assign','\n'.join(program)+'\n');compile_cpp('visible',['-DARITY=5'])
    subprocess.run([R/'visible',R,'Visible'],check=True,env=dict(clean(),OMP_NUM_THREADS='5'))
    seal('Visible',arms,dict(policy=sha(root/'assign'),fitter=sha(T/'visible.h')))
    replay('Visible')
if __name__=='__main__':run()
