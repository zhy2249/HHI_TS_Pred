from thirteen import *
from port12 import sub
def src(k):return (lab12/k).read_text()
def new(s):
 return s.replace('from twelve import *','from thirteen import *').replace('wk=work12;dist=pub12;srcdir=lab12;take=tab12;export=save12;tb=tb12','wk=work13;dist=pub13;srcdir=lab13;take=tab13;export=save13;tb=tb13').replace('replay12','replay13').replace('Read12','Read13').replace('D6-12','D6-13')
def names(s):return s.replace('Axis4','PrismS').replace('Axis8','PrismH').replace('Pulse8','Axis8').replace('Pulse4','Axis4')
def codes(s):
 for a,b in [('68c','68d'),('65c','65d'),('68b','68c')]:s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a.upper(),'0xD'+b.upper())
 return s
def generate():
 z=codes(new(src('replay12.cpp')))
 z=sub(z,('spatial12.hpp','prism13.hpp'),('pulse11::Large anchor','extension12::Large anchor'),('extension12::Large wide','prism13::Strong wide'),('extension12::Light light','prism13::Compact light'),('  if(method==0xd68c)return anchor.query(e,z);',''),('if(method==0xd68d)r.feed(wide);else r.feed(light);','if(method==0xd68c)r.feed(anchor);else if(method==0xd68d)r.feed(wide);else r.feed(light);'),('  if(method==0xd68d)return wide.query(e,z);','  if(method==0xd68c)return anchor.query(e,z);\n  if(method==0xd68d)return wide.query(e,z);'),('if(id==0xd68d||id==0xd65d)','if(id==0xd68c||id==0xd68d||id==0xd65d)'))
 put(lab13/'replay13.cpp',z)
 z=codes(new(src('decoder12.cpp')))
 z=sub(z,('spatial12.hpp','prism13.hpp'),('extension12::Large','prism13::Strong'),('extension12::Light','prism13::Compact'),('P8_CHECK,Q4_CHECK,S8_CHECK);','P8_CHECK,Q4_CHECK,S8_CHECK,H13_CHECK);'),('Y4_CHECK,P8_CHECK,Q4_CHECK,S4_CHECK);','Y8_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,L13_CHECK);'))
 put(lab13/'decoder13.cpp',z)
 z=codes(names(new(src('make12.py'))))
 z=sub(z,('Stage12VLC','Stage13VLC'),('decoder12.cpp','decoder13.cpp'),("'-I'+str(lab11)","'-I'+str(lab12),'-I'+str(lab11)"),("'-DY4_CHECK='+stamp(work10/'V2.dat')","'-DL13_CHECK='+stamp(wk/'atom3.dat')"),("'-DS4_CHECK='+stamp(work11/'B10_8.dat')","'-DH13_CHECK='+stamp(wk/'atom13.dat')"))
 put(lab13/'make13.py',z)
 z=codes(names(new(src('charge12.py'))))
 z=sub(z,('path11/tables/bvi_bits','path12/tables/bvi_bits'),("check8={(r['i'],r['label']):r for r in take('verified_check')}","snapshot={r['i']:r for r in tab12('sources_check')}"),(" if label.startswith('Axis'):assert x['digest']==check8[i,label]['digest']and abs(float(x['nominal'])-float(check8[i,label]['cost']))<.0001"," if label=='Axis8':assert x['digest']==known[i,label]['rowhash']"),("wk/'signs'","work12/'signs'"),(" with stem.with_suffix('.log')", """ v=snapshot[i];assert sha(work12/'signs'/i.zfill(3)/'phase.bin')==v['raw']and v['src']==a['source']
 with stem.with_suffix('.log')"""))
 put(lab13/'charge13.py',z)
if __name__=='__main__':generate()
