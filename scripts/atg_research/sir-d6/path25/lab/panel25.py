from twentyfive import *
def build():
 def src(name):return (lab24/(name+'24.py')).read_text()
 def change(s):
  return s.replace('twentyfour','twentyfive').replace('save24','save25').replace('tab24','tab25').replace('work24','work25').replace('tb24','tb25').replace('pub24','pub25').replace('lab24','lab25')
 c=change(src('ctc')).replace('bvi24','bvi25').replace('ctc23 as base','ctc24 as base').replace('seal24','seal25').replace('frozen24','frozen25').replace('tab23','tab24').replace('matrix24','matrix25').replace('pub23','pub24').replace('matrix23','matrix24').replace('tb23','tb24').replace('replay24','replay25').replace('==616','==792')
 c=c.replace('423c95ca0128020569c6457ffa2c1d5f717e942633db8a361afecb90e9b4ada4',sha(pub25/'frozen.json'))
 c=c.replace("(*frozen,*base.frozen,","(*frozen,*base.frozen,*base.base.frozen,")
 put(lab25/'ctc25.py',c)
 put(lab25/'proof25.py',src('proof').replace('ctc24','ctc25').replace('==792','==968').replace("'Mini23','Unknown'","'Mini23',*base.frozen,'Unknown'").replace('D6-24','D6-25'))
 put(lab25/'review25.py',change(src('review')).replace('tab23','tab24').replace('Pulse23','Joint24').replace('vs23','vs24'))
 d=change(src('rd')).replace("'Joint24']","'Joint24','Keep25','Entry25','Side25','Path25']")
 d=d.replace('ids[14:', 'ids[18:').replace('ids[2:14]','ids[2:18]').replace('ids[18:],14','ids[18:],18')
 put(lab25/'rd25.py',d)
 a=src('clock').replace('from united24 import *','from ctc25 import *').replace('Pulse23','Joint24').replace('==792','==968')
 a=a.replace(' check_executables()\n',""" check_executables()
 exe=work24/'ready/Joint24/ReadJoint24'
 z,=[v for v in tab24('rom')if v['edition']=='R2'and v['label']=='Joint24']
 assert sha(exe)==z['app']and z['legacy']=='0'
 d={q['cid']:q for q in tab24('ready')if q['label']=='Joint24'}
 assert len(d)==44 and all(d[q['cid']]['stream']==q['stream']and d[q['cid']]['app']==z['app'] for q in tab24('ctc') if q['label']=='Joint24')
 decoders['Joint24']=exe;manifest['Joint24']=z['app']
""")
 put(lab25/'clock25.py',a)
 put(lab25/'time25.py',change(src('time')).replace('Pulse23','Joint24').replace('45764','46468').replace('vs23','vs24'))
if __name__=='__main__':build()
