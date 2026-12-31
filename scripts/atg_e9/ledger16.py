"""Export immutable ordinary and bypass decisions. Never derive a predictor from the test truth."""
from scale3 import *
from tags6 import screen
train16=['fit','transfer']
hold16=['hold','extra','unseen32','freshB','market']
def generate():
    s=(t/'price14d.cpp').read_text().replace('"coherence14.h"','"Atg9Calibration.h"')
    s=s.replace('struct Term{',r'''struct Fact16 {
 uint16_t ctx,m,qPeak,qMerge,qPlain;
 States state;
 uint16_t mask;
 uint8_t kind,step,plane,inter,level,width,height,truth;
};
static_assert(sizeof(Fact16)==32);
struct Term{''')
    i=s.index('   string path[M]');j=s.index('   for(int i=0;i<v.count;i++){',i)
    s=s[:i]+'''   string store16=root+"/states16/"+v.key+"/";fs::create_directories(store16);
   ofstream coverage(store16+"trace.csv");coverage<<"case,frame,n,plain,merge,peak,direct\\n";
''' +s[j:]
    s=s.replace('      Picture f','      vector<Fact16> events;\\n      Picture f').replace('events;\\n      Picture','events;\n      Picture')
    s=s.replace('      for(auto x:f.events){','''      const bool check=(v.tag!="fit"&&v.tag!="transfer");
      for(auto x:f.events){''')
    s=s.replace('if(x.ctx==65534){ref.bypass(x.x);for(auto&y:out)y.bypass(x.x);continue;}','''if(x.ctx==65534){
           ref.bypass(x.x);for(int z:{1,6,10})out[z].bypass(x.x);
           Fact16 ev{};ev.ctx=65534;ev.truth=x.x;events.push_back(ev);continue;
        }''')
    i=s.index('        for(int z=0;z<M;z++)cost');j=s.index('        tr.update(c,g,r,y,a);',i)
    s=s[:i]+'''        for(int z:{1,6,10})out[z].regular(y,choices[z],nullptr);
        auto ctx=f.sts[j];verify(ctx.estimate()==r,"original probability");
        events.push_back({uint16_t(c),uint16_t(m),uint16_t(choices[10]),uint16_t(choices[1]),uint16_t(choices[6]),ctx,a.mask,uint8_t(a.kind),uint8_t(min(255u,unsigned(a.step))),uint8_t(a.plane),uint8_t(a.inter),uint8_t(a.depth),uint8_t(a.lw),uint8_t(a.lh),uint8_t(y)});
''' +s[j:]
    i=s.index('      for(int z=0;z<M;z++){\n        finish(out[z]',s.index('finish(ref,f.events)'))
    s=s[:i]+r'''      for(int z:{1,6,10}){
          finish(out[z],f.events);
          if(check)verify(out[z].buf==take<uint8_t>(root+"/s14_"+comparison[z]+"/"+v.key+"/"+to_string(i)+".rbsp"),"S14 parent mismatch");
      }
      store(store16+to_string(i)+".u32",events);
      coverage<<v.key<<','<<i<<','<<events.size()<<','<<out[6].buf.size()<<','<<out[1].buf.size()<<','<<out[10].buf.size()<<','<<check<<'\n';
   }
   cout<<v.key<<endl;
 }
}
'''
    (t/'facts16.cpp').write_text(s)
    (t/'facts16.hpp').write_text('#pragma once\n#include "lab.hpp"\n'+s[s.index('struct Fact16'):s.index('struct Term{')])
    compile_it('facts16')
def run16(names):
    load()
    subprocess.run([r/'facts16',r,','.join(names),'0'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    evidence=[]
    for tag,k,n,p in inventory():
        if tag not in names:continue
        a=rows(r/'states16'/k/'trace.csv');assert len(a)==n
        for i,v in enumerate(a):
            item=r/'states16'/k/f'{i}.u32'
            assert item.stat().st_size==32*int(v['n']) and (p/f'{i}.ev').stat().st_size==8*(int(v['n'])+1)
            evidence.append(dict(scope=tag,**v,hash=sha(item)))
    save(r/'states16'/('evidence_'+names[0]+'.csv'),evidence)
    print('checked',len(evidence),sum(int(v['n'])for v in evidence),flush=True)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    if sys.argv[1]=='dev':generate();run16(train16+screen)
    if sys.argv[1]=='test':run16(hold16)
