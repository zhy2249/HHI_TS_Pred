from twentyseven import *
def build():
 def src(key):return (lab26/(key+'26.py')).read_text()
 def new(s):
  s=s.replace('twentysix','twentyseven')
  for k in ('tab','save','work','tb','pub','lab','ctc','review','rd','clock','time','proof','seal','frozen','matrix','bvi','replay'):
   s=s.replace(k+'26',k+'27')
  return s
 c=new(src('ctc')).replace('ctc25 as base','ctc26 as base').replace("tab25('ctc')","tab26('ctc')").replace('==968','==1144').replace('pub25','pub26').replace('matrix25','matrix26').replace('tb25','tb26')
 c=c.replace('7b289fb8a35ed9e7b38117ce3bdf29a9932f5bc8a4527b45d9c5287af016ab95',sha(pub27/'frozen.json')).replace('*base.base.base.frozen,','*base.base.base.frozen,*base.base.base.base.frozen,')
 put(lab27/'ctc27.py',c)
 put(lab27/'proof27.py',new(src('proof')).replace('==1144','==1320').replace("'Mini23',*base.base.frozen","'Mini23',*base.base.base.frozen,*base.base.frozen").replace('D6-26','D6-27'))
 b=new(src('reviewb')).replace('old4={','wide={w["i"]:w for w in tab26("review")if w["label"]=="Wide26"};old4={').replace("vs24=delta('Joint24'),","vs24=delta('Joint24'),vs26=100*(float(wide[i]['fileBits'])-float(q['fileBits']))/d,").replace("'vs24','fee'","'vs24','vs26','fee'")
 put(lab27/'reviewb27.py',b)
 d=new(src('rd')).replace("'Slim26']","'Slim26','Twin27','Cell27','Joint27','Pair27']")
 d=d.replace('ids[22:', 'ids[26:').replace('ids[2:22]','ids[2:26]').replace('ids[26:],22','ids[26:],26')
 put(lab27/'rd27.py',d)
 c=new(src('clock')).replace('==1144','==1320').replace('Joint24','Wide26')
 c=c[:c.index(' exe=work24/')]+c[c.index(" rows=take('ctc')"):]
 put(lab27/'clock27.py',c)
 put(lab27/'time27.py',new(src('time')).replace('Joint24','Wide26').replace('vs24','vs26').replace('46468','44692'))
 a=new(src('rate')).replace("['Byte26','Wide26','Mid26','Slim26']","['Twin27','Cell27','Joint27','Pair27']").replace("tab24('frames')","tab26('frames')").replace('Joint24','Wide26')
 put(lab27/'rate27.py',a)
if __name__=='__main__':build()
