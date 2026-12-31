"""Create the new model entry from the checked E8.4 source; no previous worktree is touched."""
from pathlib import Path
import sys
src=Path(sys.argv[1])/'source'
dest=Path('source')
def edit(key,pairs):
 s=(src/key).read_text()
 for a,b in pairs:
    assert s.count(a)==1,(key,a)
    s=s.replace(a,b)
 (dest/key).write_text(s)
lib='Lib/'
cfg='#include "Atg85Config.h"'
edit('Lib/CommonLib/AtgPathConfig.h',[
 ('#include <cstdlib>','#include <cstdlib>\n'+cfg),
 ('  if (newMode &&', '''  const char *lite = std::getenv("HHI_ATG_E85");
  if (lite && (*lite < '0' || *lite > '0'+Atg85::profiles || lite[1])) return -1;
  const int chosen = lite ? *lite-'0' : (s || newMode ? 0 : JVET_BJUT_ATG_E85);
  if (chosen) return (!JVET_BJUT_ATG_E85 || s || newMode) ? -1 : 6 + chosen;
  if (newMode &&'''),
 ('return JVET_BJUT_ATG_E83 && m == 5','return Atg85::mark(m) ? Atg85::mark(m) : JVET_BJUT_ATG_E83 && m == 5'),
 ('return JVET_BJUT_ATG_E83 && w == 0xe831','return Atg85::fromMark(w) ? Atg85::fromMark(w) : JVET_BJUT_ATG_E83 && w == 0xe831')])
for bin in ('Encoder','Decoder'):
  name='Lib/'+bin+'Lib/Bin'+bin
  edits=[('mode > (JVET_BJUT_ATG_E83 ? 6u : 4u)','mode > (JVET_BJUT_ATG_E85 ? 6u+Atg85::profiles : JVET_BJUT_ATG_E83 ? 6u : 4u)')]
  if bin=='Encoder':
    edits+=[('#include "CommonLib/AtgPath.h"','#include "CommonLib/AtgPath.h"\n#include "CommonLib/Atg85Config.h"')]
  edit(name+'.h',edits)
  regular='''  unsigned used = path.mode ? path.row(ctxId, base, m_range) : base;
#if JVET_BJUT_ATG_E83
  if (path.mode >= 5) used = Atg83::project(path,ctxId,base,used);
#endif'''
  observe='''#if JVET_BJUT_ATG_E83
  if (path.mode >= 5) Atg83::observe(path,ctxId,base,bin);
#endif
  if (path.mode) path.push(ctxId, base, bin);'''
  changes=[
    ('#include "CommonLib/Atg83.h"', '''#include "CommonLib/Atg83.h"
#if JVET_BJUT_ATG_E85
#include "CommonLib/Atg85.h"
#endif'''),
    (regular,'''  unsigned used;
#if JVET_BJUT_ATG_E85
  Atg83Direct::Pending event85;
  if (path.mode >= 7)
  {
    used = Atg85::request(path,ctxId,base,Atg82::families[ctxId],probModel,event85);
  }
  else
#endif
  {
    used = path.mode ? path.row(ctxId, base, m_range) : base;
#if JVET_BJUT_ATG_E83
    if (path.mode >= 5) used = Atg83::project(path,ctxId,base,used);
#endif
  }'''),
    (observe,'''#if JVET_BJUT_ATG_E85
  if (path.mode >= 7)
  {
    Atg85::finish(path,ctxId,base,bin,Atg82::families[ctxId],event85);
  }
  else
#endif
  {
#if JVET_BJUT_ATG_E83
    if (path.mode >= 5) Atg83::observe(path,ctxId,base,bin);
#endif
    if (path.mode) path.push(ctxId, base, bin);
  }''')]
  if bin=='Decoder':
     changes+=[('    const unsigned used =\n#if JVET_BJUT_ATG_E84','''    const unsigned used =
#if JVET_BJUT_ATG_E85
      path.mode >= 7 ? Atg85::request(path,ctxId,q,g,probModel,pending) :
#endif
#if JVET_BJUT_ATG_E84''')]
     changes+=[('''#if JVET_BJUT_ATG_E83
    pending.finish(y);
#endif
    Atg82::push(path,ctxId,q,y,g);''','''#if JVET_BJUT_ATG_E85
    if (path.mode >= 7)
    {
      Atg85::finish(path,ctxId,q,y,g,pending);
    }
    else
#endif
    {
#if JVET_BJUT_ATG_E83
      pending.finish(y);
#endif
      Atg82::push(path,ctxId,q,y,g);
    }''')]
  edit(name+'.cpp',changes)
  # The deployed E8.5 tables never query the bypass counter or suffix.
  f=dest/(name+'.cpp')
  f.write_text(f.read_text().replace('if (path.mode >= 2) path.ep(', 'if (path.mode >= 2 && path.mode < 7) path.ep('))
edit('App/EncoderApp/encmain.cpp',[
 ('pathMode > 4 ? pathMode-4 : 0);','''pathMode > 4 && pathMode < 7 ? pathMode-4 : 0);
  fprintf(stdout, "ATG E8.5 encoder compiled=%d profile=%d revision=%s\\n", int(JVET_BJUT_ATG_E85),
          pathMode >= 7 ? pathMode-6 : 0, Atg85::revision);'''),
 ('HHI_ATG_E81/HHI_ATG_E83 mode.','HHI_ATG_E81/HHI_ATG_E83/HHI_ATG_E85 mode.')])
edit('App/DecoderApp/decmain.cpp',[('  int returnCode = EXIT_SUCCESS;', '''  fprintf(stdout, "ATG E8.5 decoder compiled=%d revision=%s source=SPS common=off\\n",
          int(JVET_BJUT_ATG_E85), Atg85::revision);
  int returnCode = EXIT_SUCCESS;''')])
edit('Lib/DecoderLib/VLCReader.cpp',[
 ('pcSPS->m_atgPathMode > 4 ? pcSPS->m_atgPathMode-4 : 0);','''pcSPS->m_atgPathMode > 4 && pcSPS->m_atgPathMode < 7 ? pcSPS->m_atgPathMode-4 : 0);
  msg(INFO, "ATG E8.5 SPS profile=%u\\\\n", pcSPS->m_atgPathMode >= 7 ? pcSPS->m_atgPathMode-6 : 0);'''.replace('\\\\n','\\n'))])

# CP1 needs the mode class, but not motion-search state. The old profiles keep their original observation route.
for key in ('Lib/EncoderLib/CABACWriter.cpp','Lib/DecoderLib/CABACReader.cpp'):
    f=dest/key
    x=f.read_text()
    before='    if (p.mode >= 5) Atg83::predict(p.evidence,cu);'
    assert x.count(before)==1
    x=x.replace(before,'''#if JVET_BJUT_ATG_E85
    if (p.mode >= 7) p.evidence.prediction=Atg83::typeOf(cu);
    else
#endif
    if (p.mode >= 5) Atg83::predict(p.evidence,cu);''')
    f.write_text(x)
