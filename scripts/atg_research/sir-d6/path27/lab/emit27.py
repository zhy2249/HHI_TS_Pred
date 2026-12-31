from twentyseven import *
from make13 import stamp
def generate():
 s=(lab25/'replay25.cpp').read_text().replace('#include "model25.hpp"','#include "joined24.hpp"\n#include "joined27.hpp"')
 s=s.replace(' && (Variant==0||e.role<14||e.role>16)','').replace('0xd6c','0xd6e')
 for old,r in zip(['Keep25','Entry25','Side25','Path25'],tab27('cards'),strict=True):
  name=r['name'];s=s.replace(old,name)
  s=re.sub(r'survivor::Path<\d+,\d+> '+name+';', 'joined27::Engine<'+r['K']+','+r['bits']+'> '+name+';',s)
  path=work27/r['model']
  a=s.index(name+'.load25(');b=s.index(';',a)
  s=s[:a]+name+'.load18(path+"/path27/work/'+r['model']+'",path,'+stamp(path)+',0,0,'+stamp(path.with_suffix('.bin.pulse'))+')'+s[b:]
 put(lab27/'replay27.cpp',s)
 for key in ('audit','bvi'):
  b=(lab25/(key+'25.py')).read_text().replace('twentyfive','twentyseven').replace('25','27').replace('sha276','sha256')
  put(lab27/(key+'27.py'),b)
if __name__=='__main__':generate()
