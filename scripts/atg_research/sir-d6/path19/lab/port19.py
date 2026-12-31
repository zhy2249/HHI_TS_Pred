from nineteen import *
from make19 import compile19
def source(n):return(lab18/n).read_text()
def convert(v):
 return v.replace('from eighteen import *','from nineteen import *').replace('wk=work18;dist=pub18;srcdir=lab18;take=tab18;export=save18;tb=tb18','wk=work19;dist=pub19;srcdir=lab19;take=tab19;export=save19;tb=tb19').replace('Pair17','Wave18').replace('replay18','replay19').replace('path17/tables/','path18/tables/')
def export():
 key=tab19('policies')[1];assert key['label']=='cut2'
 tab=bytes.fromhex(key['mask'])
 assert (work19/'rules.dat').read_bytes()[49:98]==tab
 body=(lab19/'fast19.hpp').read_text()
 i=body.index(' bool upper=false;');j=body.index(' Data18<Fine> net;',i)
 body=body[:i]+body[j:]
 body=body.replace(' U masks[49]{};',' inline static constexpr U masks[49]={'+','.join(map(str,tab))+'};')
 body=body.replace('  Wave','  Wave')
 put(lab19/'route19.hpp',body)
 s=source('driver18.hpp').replace('#include "driver17.hpp"','#include "driver18.hpp"\n#include "route19.hpp"').replace('namespace route18','namespace control19').replace('route17::Tape','route18::Tape').replace('template<bool V,int S,bool Mean>','').replace('direct18::Engine<V,S,Mean>&p','path19::Light&p')
 put(lab19/'driver19.hpp',s)
 z=source('replay18.cpp').replace('driver18.hpp','driver19.hpp').replace('pack17::Pair anchor','direct18::Wave anchor').replace('route18::Tape','control19::Tape').replace('direct18::Wave wide','path19::Light wide')
 z=z.replace('0xd694','0xd697').replace('0xd691','0xd694')
 z=z.replace(' direct18::Swift one;\n direct18::Byte light;\n','').replace('one.prepare(path);wide.prepare(path);light.prepare(path);','wide.prepare(path);').replace('one.reset();wide.reset();light.reset();','wide.reset();').replace('else if(method==0xd696)r.feed(one);else r.feed(light);','else throw runtime_error("wrong stream");')
 z=z.replace('assert(method==0xd695);return tape.predict(light,e,z,scan);','throw runtime_error("wrong code");')
 z=z.replace('0xd694,0xd695,0xd697,0xd696','0xd694,0xd697').replace('||id==0xd695||id==0xd696','')
 z='\n'.join(l for l in z.splitlines()if not('0xd695'in l or '0xd696'in l))+'\n'
 z=z.replace('[6]','[4]').replace('k<6','k<4').replace('item,f,argv[4]','item,f,argv[6]')
 put(lab19/'replay19.cpp',z)
 s=source('decoder18.cpp').replace('run18.hpp','route19.hpp').replace('direct18::MODEL18','path19::Light').replace('D6-18','D6-19')
 put(lab19/'decoder19.cpp',s)
 s=(work18/'Wave18/Stage18VLC.cpp').read_text().replace('D6-18','D6-19').replace('0xD694','0xD697').replace('"Wave18"','"Gate19"')
 assert '0xD697'in s and '"Gate19"'in s
 put(work19/'Vlc19.cpp',s)
 z=convert(source('charge18streams.py'))
 i=z.index('codes={');j=z.index('source=',i)
 z=z[:i]+"""codes={65535:'Current',567:'567',0xd694:'Wave18',0xd697:'Gate19'}
"""+z[j:]
 z=z.replace('len(out)==6','len(out)==4').replace('len(arr)//6','len(arr)//4')
 put(lab19/'charge19.py',z)
 z=source('pre18.py').replace('charge18streams','charge19').replace('replay18','replay19').replace('Read18','Read').replace('save18','save19')
 i=z.index(" for a in tab18('cards')");j=z.index(' rows=[]',i)
 z=z[:i]+""" prev['Gate19']=next(x for x in tab19('preserve')if x['i']==i and x['code']=='13')
"""+z[j:]
 z=z.replace("  if key==65535:assert body==data","  if key==65535:assert body==data\n  if name=='Wave18':assert signal(body,key)==(work18/'dev'/i.zfill(3)/'Wave18.bin').read_bytes()")
 put(lab19/'pre19.py',z)
if __name__=='__main__':
 export()
 if 'build'in sys.argv:compile19(sys.argv[2]if len(sys.argv)>2 else p/'e10-q2/HHI',dest='Gate19',vlc=work19/'Vlc19.cpp',slot=root/'path2/work/StageBin.cpp',code='0xd697',driver=lab19/'decoder19.cpp')
