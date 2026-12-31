from eighteen import *
from compact18 import combine
from port12 import sub
from makeprobe18 import pop
variants=[('Wave18',3,'v',3,1,0xd694),('Byte18',9,'i',7,1,0xd695),('Swift18',5,'v',7,0,0xd696)]
def cards():
 ret=[]
 for name,k,arm,mode,center,num in variants:
  x=combine(arm,5,name);x.update(signal=hex(num),variant=k,speed=mode,center=center,gate=1645,fixed=14306+x['nbytes']+1645+108+272+637+796)
  ret.append(x)
 save18('cards',ret)
def src(f):return (lab17/f).read_text()
def names(s):return s.replace('One17','Swift18').replace('Lean17','Byte18').replace('Pair17','Wave18').replace('Sum384','Pair17')
def codes(s):return s.replace('0xd691','0xd694').replace('0xd692','0xd695').replace('0xd693','0xd696').replace('0xd670','0xd691')
def shift(s):
 return s.replace('from seventeen import *','from eighteen import *').replace('wk=work17;dist=pub17;srcdir=lab17;take=tab17;export=save17;tb=tb17','wk=work18;dist=pub18;srcdir=lab18;take=tab18;export=save18;tb=tb18').replace('replay17','replay18').replace('Read17','Read18').replace('D6-17','D6-18')
def generate():
 s=src('driver17.hpp').replace('#include "small17.hpp"','#include "driver17.hpp"\n#include "run18.hpp"').replace('route17','route18').replace('run16::','route17::').replace('template<int M,bool Mean>','template<bool V,int S,bool Mean>').replace('pack17::Engine<M,Mean>','direct18::Engine<V,S,Mean>')
 put(lab18/'driver18.hpp',s)
 s=src('run18.hpp')if False else (lab18/'run18.hpp').read_text()
 s=s[:s.index('\nusing Wave=')] if '\nusing Wave='in s else s[:s.rfind('}')]
 s=s.replace('(Fine?"Wave18.bin":"Byte18.bin")','(Fine?(Mean?"Wave18.bin":"Swift18.bin"):"Byte18.bin")')
 s+='\nusing Wave=Engine<true,3>;\nusing Byte=Engine<false,7>;\nusing Swift=Engine<true,7,false>;\n}\n'
 put(lab18/'run18.hpp',s)
 s=codes(src('replay17.cpp'))
 s=sub(s,('driver17.hpp','driver18.hpp'),('route17::','route18::'),('fold16::Small15','pack17::Pair'),('pack17::Pair wide','direct18::Wave wide'),('pack17::Lean','direct18::Byte'),('pack17::One','direct18::Swift'))
 put(lab18/'replay18.cpp',s)
 s=names(src('match17.cpp')).replace('deploy17.hpp','driver18.hpp').replace('transport17::Replay','route18::Tape').replace('live17::Pair','direct18::Wave').replace('live17::Lean','direct18::Byte').replace('live17::One','direct18::Swift').replace('feedback17::Bank17<1>::group(p.t)]==3','p.adapt.group(p.t)]==(is_same_v<Arc,direct18::Wave>?3:7)').replace('/path17/tables/','/path18/tables/')
 put(lab18/'match18.cpp',s)
 s=shift(src('decoder17.cpp')).replace('small17.hpp','run18.hpp').replace('pack17::MODEL17','direct18::MODEL18').replace('CODE17','CODE18').replace('BASE17','BASE18').replace('FEEDBACK17','GATE18')
 put(lab18/'decoder18.cpp',s)
 s=shift(src('make17.py'))
 s=pop(s,'def gen():','def build(host):','')
 s=s.replace('lab17','lab18').replace('work17','work18').replace('tab17','tab18').replace('range(16,','range(17,').replace('MODEL17','MODEL18').replace('CODE17','CODE18').replace('BASE17','BASE18').replace('FEEDBACK17','GATE18').replace('decoder17','decoder18').replace('Stage17','Stage18')
 s=s.replace("stamp(work15/'Arc384.dat')","stamp(work18/(name+'.bin'))").replace("'-DGATE18='+stamp(work18/(name+'.bin'))","'-DGATE18='+stamp(work18/'Gate18.bin')").replace(" if not (lab18/'decoder18.cpp').exists():gen()\n","")
 put(lab18/'make18.py',s)
 s=names(codes(shift(src('charge17streams.py')))).replace('path16/tables/bvi_bits','path17/tables/bvi_bits')
 s=s.replace('known.update({(r[',"""known.update({(r['i'],r['label']):r for r in read(root/'path16/tables/bvi_bits.csv')if r['label']=='Sum512'})
known.update({(r[""")
 put(lab18/'charge18streams.py',s)
 s=shift(src('probe17.py')).replace('charge17streams','charge18streams').replace('save17','save18').replace('tab17','tab18')
 s=pop(s,"  prev[a['name']]",' rows=[]',"""  prev[a['name']]=next(x for x in tab18('paths')if x['i']==i and x['variant']==a['variant'])
""")
 put(lab18/'pre18.py',s)
if __name__=='__main__':cards();generate()
