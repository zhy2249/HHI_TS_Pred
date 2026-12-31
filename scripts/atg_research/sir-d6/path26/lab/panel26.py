from twentysix import *
def build():
 def src(key):return (lab25/(key+'25.py')).read_text()
 def new(s):
  s=s.replace('twentyfive','twentysix')
  for k in ('tab','save','work','tb','pub','lab','ctc','review','rd','clock','time','proof','seal','frozen','matrix','bvi','replay'):
   s=s.replace(k+'25',k+'26')
  return s
 c=new(src('ctc')).replace('ctc24 as base','ctc25 as base').replace("tab24('ctc')","tab25('ctc')").replace('==792','==968').replace('pub24','pub25').replace('matrix24','matrix25').replace('tb24','tb25')
 c=c.replace('3691c0275f6338a8542e37dc54380027ac2ec6a57a8a1c95f34734ae4c755f3f',sha(pub26/'frozen.json')).replace('(*frozen,*base.frozen,*base.base.frozen,','(*frozen,*base.frozen,*base.base.frozen,*base.base.base.frozen,')
 put(lab26/'ctc26.py',c)
 put(lab26/'proof26.py',new(src('proof')).replace('==968','==1144').replace("'Mini23',*base.frozen","'Mini23',*base.base.frozen,*base.frozen").replace('D6-25','D6-26'))
 put(lab26/'reviewb26.py',new(src('review')))
 d=new(src('rd')).replace("'Path25']","'Path25','Byte26','Wide26','Mid26','Slim26']")
 d=d.replace('ids[18:', 'ids[22:').replace('ids[2:18]','ids[2:22]').replace('ids[22:],18','ids[22:],22')
 put(lab26/'rd26.py',d)
 put(lab26/'clock26.py',new(src('clock')).replace('==968','==1144'))
 put(lab26/'time26.py',new(src('time')))
 a=new(src('rate')).replace("['Keep25','Entry25','Side25','Path25']","['Byte26','Wide26','Mid26','Slim26']")
 put(lab26/'rate26.py',a)
if __name__=='__main__':build()
