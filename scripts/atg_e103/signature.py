from common103 import *
from dag103 import collect
def process(tag,base):
    folder=R/'map'/tag;collect(base,folder)
    subprocess.run([R/'signature',R,base,folder/'rank.csv'],check=True)
    z=rows(folder/'rank.csv')
    assert len(z)==20
    def avg(k):return sum(float(x[k])*int(x['count'])for x in z)/sum(int(x['count']) for x in z)
    print(tag,'weighted',[(k,round(avg(k),3))for k in ['tests','unique_predicates','affine_rank','bits','joint_H','sum_H']],flush=True)
    sync()
if __name__=='__main__':
    for _ in range(300):
        if (R/'timing/budget/totals.csv').exists():break
        time.sleep(2)
    assert len(rows(R/'timing/budget/clock.csv'))==64
    compile_cpp('signature')
    for name,p in [('W1',R2/'Scale/slow'),('A1',R/'Renew/r7'),('B1',R/'Flow/d18'),('B2',R/'Flow/d12'),('B3',R/'Flow/z22'),('B4',R/'Flow/dmini')]:process(name,p)
