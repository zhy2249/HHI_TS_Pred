"""Materialise two tables of compare-and-branch nodes with exactly quantised leaf scores."""
from foundation import *
src=(t/'forest.cpp').read_text()
def alter(before,after):
    global src
    assert src.count(before)==1,before
    src=src.replace(before,after)
alter('#include "features.hpp"','#include "spatial.hpp"')
alter('uint8_t attr,left,right,pad;', 'uint16_t attr; uint8_t left,right;')
src=src.replace('attr!=255','attr!=65535').replace('attr<235','attr<482')
alter('int apply(const Record&f)const','int apply(const Record&f,const More&u)const')
alter('f.u[p->attr]<=p->v','(p->attr<235?f.u[p->attr]:u.u[p->attr-235])<=p->v')
alter('auto v=samples[h];','''auto v=samples[h];
  auto block=take<Packet>(dir+"/land/"+v.key+"/nodes.bin");size_t pos=0;Map now,past;''')
alter('Trace z{};','Geo geo{}; Trace z{};')
alter('const auto&view=f.view[j];z.begin(view);','''while(pos<block.size()&&block[pos].frame==unsigned(i+1)&&block[pos].tick<=j)geo.enter(block[pos++],now,past);
    const auto&view=f.view[j];z.begin(view);
    More u;u.make(geo,view,g,r,m,f.sts[j]);''')
alter('forest[g].apply(rec)','forest[g].apply(rec,u)')
alter('z.update(c,g,r,y,view);','z.update(c,g,r,y,view);geo.update(g,m,y,view);')
alter('finish(ref,f.events);','''while(pos<block.size()&&block[pos].frame==unsigned(i+1)){verify(block[pos].tick==j,"end tick");geo.enter(block[pos++],now,past);}
   now.assign(geo.node,geo.cur);swap(now,past);now.clear();
   finish(ref,f.events);''')
(t/'geo.cpp').write_text(src)
s=(t/'forest.py').read_text().replace('(255,0,0,0,','(65535,0,0,0,').replace("'<BBBBHh',a,l,h,0,v,diff","'<HBBHh',a,l,h,v,diff")
(t/'export_geo.py').write_text(s)

