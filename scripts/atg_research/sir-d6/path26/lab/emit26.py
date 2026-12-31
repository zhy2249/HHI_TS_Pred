from twentysix import *
from make13 import stamp
def generate():
 s=(lab25/'replay25.cpp').read_text().replace('#include "model25.hpp"','#include "joined24.hpp"\n#include "joined26.hpp"')
 s=s.replace(' && (Variant==0||e.role<14||e.role>16)','').replace('0xd6c','0xd6d')
 for old,r in zip(['Keep25','Entry25','Side25','Path25'],tab26('cards'),strict=True):
  name=r['name'];s=s.replace(old,name)
  s=re.sub(r'survivor::Path<\d+,\d+> '+name+';', 'joined26::Engine<'+r['rows']+','+r['direct']+'> '+name+';',s)
  path=work26/r['model']
  a=s.index(name+'.load25(');b=s.index(';',a)
  s=s[:a]+name+'.load18(path+"/path26/work/'+r['model']+'",path,'+stamp(path)+',0,0,'+stamp(path.with_suffix('.bin.pulse'))+')'+s[b:]
 put(lab26/'replay26.cpp',s)
 for key in ('audit','bvi'):
  b=(lab25/(key+'25.py')).read_text().replace('twentyfive','twentysix').replace('25','26').replace('sha266','sha256')
  put(lab26/(key+'26.py'),b)
if __name__=='__main__':generate()
