from cases import *
def collect(mode,jobs):
 for k in jobs:
    z=cases[k];trans('old'+mode,'Unified',k,z,True)
    if z['role']=='dev' or z['cfg']=='RA' and z['title']=='BasketballDrill' and z['q']in [27,37]:trans('old'+mode,'Original',k,z)
if __name__=='__main__':
 which=('fit','dev')
 jobs=sorted([k for k,z in cases.items()if z['role']in which and z['digest']],key=lambda k:(cases[k]['role']=='fit',cases[k]['cfg']=='LB',-cases[k]['q']))
 with cf.ThreadPoolExecutor(2)as pool:
    list(pool.map(lambda m:collect(m,jobs),('1','3')))
