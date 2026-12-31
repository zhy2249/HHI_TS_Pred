from emit import *
def one(pair):
 h,f=pair;n=identity(h,f)
 path=root/'bin'/n;path.mkdir(exist_ok=True)
 src=proj/'source/Lib/CommonLib/Contexts.cpp'
 obj=root/'builds'/(n+'.o')
 if not obj.exists():
  build_obj(proj,src,'CommonLib',obj,['-DJVET_BJUT_ATG_E10_ST1='+str(h),'-DJVET_BJUT_ATG_E10_ST1_SCOPE='+str(f)])
 for app in sys.argv[1:]:
  opt=app+'App'
  dest=path/opt
  if not dest.exists():link(proj,opt,[obj],dest)
  assert sha(dest)
  log(n,app,sha(dest)[:16])
def main():
 for h in [1,2,3,4,5,6,7,8,9,10,11,12]:
  assert (h,-1) in variants()
 for app in sys.argv[1:]:
  while not (proj/'bin/release'/(app+'App')).exists():time.sleep(3)
  time.sleep(1)
 with cf.ThreadPoolExecutor(2)as workers:list(workers.map(one,variants()))
if __name__=='__main__':main()
