from port11 import *
def go():
 s=new(src('ctc10.py'))
 a=s.index('codes=');b=s.index('decoders=')
 s=s[:a]+names(codes(s[a:b]))+s[b:]
 s=sub(s,("path9/tables/ctc.csv","path10/tables/ctc.csv"),("path9/release/matrix9.json","path10/release/matrix10.json"),
  ("'Scale4':wk/'Read11','Scale8':wk/'Read11'","'Scale4':work10/'Read10','Scale8':work10/'Read10','Pulse4':wk/'Read11','Pulse8':wk/'Read11'"),
  ("identities['Flow4']=","identities['Scale4']='0xD65A';identities['Flow8']='0xD689';identities['Flow4']="),
  ("else work9/'ctc'","else work10/'ctc'/x['cid'].zfill(3)if l in ('Scale4','Scale8')else work9/'ctc'"),
  (sha(pub10/'frozen.json'),sha(pub11/'frozen.json')),("vsFlow8","vsScale8"),("dist/'matrix10.json'","dist/'matrix11.json'"),
  ("if mode in ('Scale4'","if mode in ('Pulse4','Pulse8','Scale4'"))
 put(lab11/'ctc11.py',s)
 s=names(new(src('proof10.py'))).replace('ctc10','ctc11').replace('flow8_exact','scale8_exact').replace("('Pulse8','Scale8','expected unique SIR-D6-09 identity')","('Pulse8','Scale8','expected unique SIR-D6-10 identity')").replace("'A4','Scale8','Scale4','Proj4'","'A4','Scale8','Scale4','Flow8','Flow4','Proj4'")
 put(lab11/'proof11.py',s)
 s=names(new(src('time10.py'))).replace('ctc10','ctc11').replace('tb10/','tb11/')
 put(lab11/'time11.py',s)
 for k in ('rd','noise'):
  s=names(new(src(k+'10.py')))
  put(lab11/(k+'11.py'),s)
if __name__=='__main__':go()
