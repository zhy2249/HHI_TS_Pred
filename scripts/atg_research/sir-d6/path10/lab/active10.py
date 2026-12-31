from port10 import *
def active():
 s=new(src('ctc9.py'))
 a=s.index('codes=');b=s.index('decoders=')
 s=s[:a]+names(codes(s[a:b])).replace("'Edge4'","'Flow4'")+s[b:]
 s=sub(s,("path8/tables/ctc.csv","path9/tables/ctc.csv"),("path8/release/matrix8.json","path9/release/matrix9.json"),
   ("'Flow8':wk/'Read10','Flow4':wk/'Read10'","'Flow8':work9/'Read09','Flow4':work9/'Read09','Scale4':wk/'Read10','Scale8':wk/'Read10'"),
   ("identities['567']=","identities['Flow4']='0xD659';identities['Proj4']='0xD688';identities['567']="),
   ("else root/'path8/work/ctc'", "else work9/'ctc'/x['cid'].zfill(3)if l in ('Flow4','Flow8')else root/'path8/work/ctc'"),
   (sha(pub9/'frozen.json'),sha(pub10/'frozen.json')),("vsProj4","vsFlow8"),("dist/'matrix9.json'","dist/'matrix10.json'"),
   ("if mode in ('Flow4'","if mode in ('Scale4','Scale8','Flow4'"))
 put(lab10/'ctc10.py',s)
 s=names(new(src('proof9.py'))).replace('ctc9','ctc10').replace('proj4_exact','flow8_exact').replace("('Scale8','Flow8','expected unique SIR-D6-08 identity')","('Scale8','Flow8','expected unique SIR-D6-09 identity')").replace("'A4','Flow8','Edge4'","'A4','Flow8','Flow4','Proj4','Edge4'")
 put(lab10/'proof10.py',s)
 s=names(new(src('time9.py'))).replace('ctc9','ctc10').replace('tb9/','tb10/')
 put(lab10/'time10.py',s)
 for k in ('rd','noise'):
  s=names(new(src(k+'9.py'))).replace("Edge4","Flow4")
  put(lab10/(k+'10.py'),s)
if __name__=='__main__':active()

