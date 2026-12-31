from equal11 import *
from deploy11 import *
def native(tag):
    def execute(v):
        core,category,qp=v
        return complete(tag,core,category,qp)
    points=[(0,'C',37),(2,'E',37)]
    with futures.ThreadPoolExecutor(len(points))as pool:
        data=list(pool.map(execute,points))
    dump(R/'native'/(tag+'_direct.csv'),data);sync()
if __name__=='__main__':native(sys.argv[1])

