from closed11 import *
from deploy11 import roster
def complete(tag,core,category,qp):
    for _ in range(1200):
        if(R/tag/'smoke.csv').is_file():break
        time.sleep(3)
    assert (R/tag/'smoke.csv').is_file()
    z=next(i for i in selected('main',str(qp)) if i['category']==category)
    data=item((tag,1,z,core))
    assert data['samples']==data['current_samples']
    assert sha(R/tag/'streams'/roster(tag)[1]/z['case']/'stream.bin')==data['sha256']
    print('identical',tag,z['case'],data['sha256'],flush=True)
    return data
if __name__=='__main__':
    tasks=[['B1','B4','B5'],['B3','B5','B4']]
    def work(i):return [complete(a,[4,8][i],'CE'[i],37)for a in tasks[i]]
    with futures.ThreadPoolExecutor(2)as ex:dump(R/'native/direct.csv',sum(ex.map(work,range(2)),[]))


