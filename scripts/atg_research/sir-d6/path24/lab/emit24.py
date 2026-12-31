from twentyfour import *
def gen():
 s=(lab23/'replay23.cpp').read_text().replace('#include "link23.hpp"','#include "link23.hpp"\n#include "link24.hpp"\n#include <type_traits>')
 s=s.replace('e.r=prior16::predict(e.u,p.amount);','if constexpr(Variant==0)e.r=prior16::predict(e.u,p.amount);\n   else e.r=0;')
 s=s.replace('int a=Variant==2?compact[j][q[i]]:model[Variant][j][q[i]];','int a=model[0][j][q[i]];')
 s=s.replace('route21::Split baseline;','link23::Engine<16,1,1,1> baseline;')
 s=s.replace('baseline.prepare(path);','baseline.load18(path+"/path23/work/core42P.bin",path);')
 s=s.replace('tape.predict(baseline,e,z,scan)','tape.score23<0>(baseline,e,z,scan)')
 for old,new in zip(tab23('cards'),tab24('cards')):
  x,y=old['name'],new['name']
  s=s.replace('link23::Engine<'+','.join(old[k]for k in ('width','period','variable','pack'))+'> '+x+';', 'link24::Engine<'+new['form']+'> '+y+';')
  s=s.replace(x+'.load18(path+"/path23/work/'+old['params']+'",path);',y+'.load18(path+"/path24/work/'+new['model']+'",path);')
  s=s.replace(old['code'],new['code']).replace(x,y)
  s=re.sub(r'tape\.score23<\d>\('+y,'tape.score23<1>('+y,s)
 s=s.replace('0xd699','0xd6a1')
 put(lab24/'replay24.cpp',s)
 v=(lab23/'bvi23.py').read_text().replace('from twentythree import','from twentyfour import').replace('tab23(','tab24(').replace('save23(','save24(')
 v=v.replace('replay23','replay24').replace('work23','work24').replace('pub23','pub24').replace("0xd699:'Split21'","0xd6a1:'Pulse23'").replace("'Current','567','Split21'","'Current','567','Pulse23'")
 v=v.replace("for r in tab21('bvi_bits')","for r in tab23('review')").replace("dig==r['digest']and q['digest']==r['rowhash']","dig==r['stream']and q['digest']==r['digest']")
 v=v.replace("k==0xd699:assert enc==(work21/'dev'/n/'Split21.bin')","k==0xd6a1:assert enc==(work23/'dev'/n/'Pulse23.bin')")
 a=v.index("   f,=[z for z in tab24('cards')");b=v.index("   assert x['digest']",a)
 v=v[:a]+'''   x,=[z for z in tab24('packed')if z['i']==i and z['label']==tag]
'''+v[b:]
 put(lab24/'bvi24.py',v)
if __name__=='__main__':gen()
