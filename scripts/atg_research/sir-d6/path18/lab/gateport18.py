from port18 import *
def adapt(s):
 return names(codes(shift(s))).replace('from ctc17 import','from ctc18 import').replace("tb17/","tb18/").replace("matrix17.json","matrix18.json")
def create():
 s=adapt(src('ctc17.py'))
 s=s.replace("root/'path16/tables/ctc.csv'","root/'path17/tables/ctc.csv'").replace("root/'path16/release/matrix16.json'","root/'path17/release/matrix17.json'")
 s=sub(s,('==308','==352'),('2b41b90fbd86f18d6aabe644fd3538fefe8a6be3217d3780d32d59b1ab505e14','fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3'),
  ("'Pair17':work16/'Read16Pair17'","'Sum384':work16/'Read16Sum384','Pair17':work17/'Read17Pair17','Lean17':work17/'Read17Lean17','One17':work17/'Read17One17'"),
  ("identities['Sum512']='0xD690'","identities['Sum512']='0xD690';identities['Sum384']='0xD670'"),
  ("else work16/'ctc'/x['cid'].zfill(3)if l in ('Sum512','Pair17')","else work17/'ctc'/x['cid'].zfill(3)if l in ('Pair17','Lean17','One17')else work16/'ctc'/x['cid'].zfill(3)if l in ('Sum512','Sum384')"))
 put(lab18/'ctc18.py',s)
 s=adapt(src('proof17.py')).replace('sum384_exact','pair17_exact').replace('expected unique SIR-D6-16 identity','expected unique SIR-D6-17 identity').replace("'Pair17','Sum512','Arc512'","'Pair17','Lean17','One17','Sum384','Sum512','Arc512'")
 put(lab18/'proof18.py',s)
 for f in ['time','rd','noise']:
  s=adapt(src(f+'17.py'))
  put(lab18/(f+'18.py'),s)
if __name__=='__main__':create()
