from strictengine import seal,replay
from common103 import *
def run():
    root=R/'Strict'
    profiles={x['name']:[tuple(map(int,v.split('/'))) for v in x['alloc'].split()]for x in rows(R/'Flow/budget.csv')}
    full=[32,19,19,14,14,16,13,13,4,18,32,7,7,23,22,11,7,9,9,10]
    hi=[16,8,7,5,5,5,4,4,2,8,12,2,0,4,8,4,2,6,4,6]
    profiles['point']=list(zip(full,hi))
    profiles['v0']=[(n,n)for n in map(int,(R/'Renew/widths').read_text().split())]
    arms=[];plan=[]
    for i,(key,mode,loss)in enumerate([('v0',8,0),('v0',9,0),('v0',10,0),('point',10,2),('point',8,2),('z22',10,0),('z22',10,2),('p14',10,2),('pmini',10,2)]):
        name='s'+str(i);v=profiles[key]
        plan.append(f'{name} {mode} {loss} '+' '.join(f'{n} {k}'for n,k in v))
        write(root/name/'rules',' '.join(str(k)for n,k in v)+'\n')
        arms.append((name,4,0x6a01+i))
    write(root/'assign','\n'.join(plan)+'\n')
    for _ in range(600):
        if (R/'timing/budget/totals.csv').is_file():break
        time.sleep(2)
    assert len(rows(R/'timing/budget/clock.csv'))==64
    compile_cpp('strict',['-DARITY=5'])
    subprocess.run([R/'strict',R,'Strict'],check=True,env=dict(clean(),OMP_NUM_THREADS='3'))
    seal('Strict',arms,dict(inputs=sha(root/'assign'),source=sha(T/'strict.h')))
    replay('Strict')
if __name__=='__main__':run()
