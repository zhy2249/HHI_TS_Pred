from twentyeight import *
def build():
 def src(k):return (lab27/(k+'27.py')).read_text()
 def new(s):
  s=s.replace('twentyseven','twentyeight')
  for k in ('tab','save','work','tb','pub','lab','ctc','review','rd','clock','time','proof','seal','frozen','matrix','bvi','replay'):
   s=s.replace(k+'27',k+'28')
  return s
 c=new(src('ctc')).replace('ctc26 as base','ctc27 as base').replace("tab26('ctc')","tab27('ctc')").replace('==1144','==1320').replace('pub26','pub27').replace('matrix26','matrix27').replace('tb26','tb27')
 c=c.replace('bd8d9d1d033bbcee84f075600fd06d210f9346682a120ba788fdf1b2acb09efe',sha(pub28/'frozen.json'))
 c=c.replace('*base.base.base.base.frozen,','*base.base.base.base.frozen,*base.base.base.base.base.frozen,').replace('from bvi28 import cand,exe,codes','from bvi28 import cand,codes\nfrom same28 import exe')
 c=c.replace("tab28('pre')","tab28('pre2')").replace(" if mode=='Current':assert", " if mode in frozen:assert 'SIR-D6-28-R2 mode='+mode in text and 'EP=batch' in text\n if mode=='Current':assert")
 put(lab28/'ctc28.py',c)
 put(lab28/'proof28.py',new(src('proof')).replace('==1320','==1496').replace("'Mini23',*base.base.base.frozen","'Mini23',*base.base.base.base.frozen,*base.base.base.frozen").replace('D6-27','D6-28'))
 b=new(src('reviewb')).replace('tab26("review")','tab27("review")').replace('"Wide26"','"Joint27"').replace('vs26','vs27')
 put(lab28/'reviewb28.py',b)
 d=new(src('rd')).replace("'Pair27']","'Pair27','Fork28','Wide28','Line28','Lite28']")
 d=d.replace('ids[26:', 'ids[30:').replace('ids[2:26]','ids[2:30]').replace('ids[30:],26','ids[30:],30')
 put(lab28/'rd28.py',d)
 c=new(src('clock')).replace('==1320','==1496').replace('Wide26','Joint27')
 put(lab28/'clock28.py',c)
 put(lab28/'time28.py',new(src('time')).replace('Wide26','Joint27').replace('vs26','vs27').replace('44692','42116'))
 a=new(src('rate')).replace("['Twin27','Cell27','Joint27','Pair27']","['Fork28','Wide28','Line28','Lite28']").replace("tab26('frames')","tab27('frames')").replace('Wide26','Joint27')
 put(lab28/'rate28.py',a)
if __name__=='__main__':build()
