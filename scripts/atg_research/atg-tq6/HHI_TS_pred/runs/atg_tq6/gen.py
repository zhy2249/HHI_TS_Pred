from base6 import *
import zipfile,difflib
out=W6.parent
def root6(n,g=0):return F/('HHI'if (n,g)==(1,0)else f'S{n}G{g}')
def edit(p,s,n,g):
 def rep(a,b):
    nonlocal s
    assert s.count(a)==1,(p,a,s.count(a))
    s=s.replace(a,b)
 if p=='TypeDef.h':
    rep('#define JVET_BJUT_ATG_E10 0',f'#define JVET_BJUT_ATG_E10 {g}')
    rep('#define JVET_BJUT_TQ5 5','''#define JVET_BJUT_TQ5 0
// TQ6 SIR-4. Select only one TQ stage. Set E10, TQ5 and TQ6 to 0 for Current.
// 1 reuse ALF residual; 2 target-only guide; 3 reconstruct the same guide anew.
#define JVET_BJUT_TQ6 '''+str(n)+'''
#if JVET_BJUT_TQ6 < 0 || JVET_BJUT_TQ6 > 3 || (JVET_BJUT_TQ6 && (JVET_BJUT_TQ5 || JVET_BJUT_ATG_E10 == 1))
#error "Select one TQ6 profile with TQ5=0 and E10=0/2/3"
#endif''')
    rep('#define TQ5_STANDALONE (JVET_BJUT_ATG_E10 == 0 && (JVET_BJUT_TQ5 == 3 || JVET_BJUT_TQ5 == 5))','#define TQ5_STANDALONE (JVET_BJUT_ATG_E10 == 0 && (JVET_BJUT_TQ6 || JVET_BJUT_TQ5 == 3 || JVET_BJUT_TQ5 == 5))')
    rep('#define TQ5_ENABLED (TQ5_STANDALONE ||', '#define TQ5_ENABLED (JVET_BJUT_TQ6 || TQ5_STANDALONE ||')
    rep('#define TQ5_SOLO_ID (0xD600u + JVET_BJUT_TQ5)', '''#if JVET_BJUT_TQ6
#define TQ5_SOLO_ID (0xD660u + JVET_BJUT_TQ6)
#else
#define TQ5_SOLO_ID (0xD600u + JVET_BJUT_TQ5)
#endif''')
    rep('#define TQ5_MARKS (TQ5_ENABLED &&', '#define TQ5_MARKS (!JVET_BJUT_TQ6 && TQ5_ENABLED &&')
    rep('#define TQ5_FEEDBACK (JVET_BJUT_TQ5 == 3', '#define TQ5_FEEDBACK (JVET_BJUT_TQ6 || JVET_BJUT_TQ5 == 3')
 if p=='CommonDef.h':
    key='  return m == profile ? (tuned() ? 0xD580u : 0xD500u) + 16 * JVET_BJUT_TQ5 + profile : 0;'
    rep(key,'''#if JVET_BJUT_TQ6
  return m == profile ? (tuned() ? 0xD780u : 0xD700u) + 16 * JVET_BJUT_TQ6 + profile : 0;
#else
'''+key+'\n#endif')
 if p=='encmain.cpp':
    key='#if TQ5_STANDALONE\n  fprintf(stdout, "Current + TQ5'
    rep(key,'''#if JVET_BJUT_TQ6
#if JVET_BJUT_ATG_E10
  fprintf(stdout, "TQ6 S%d E10=%d identity=0x%04X\\n", JVET_BJUT_TQ6, JVET_BJUT_ATG_E10, e10::code(e10::profile));
#else
  fprintf(stdout, "TQ6 S%d E10=0 identity=0x%04X\\n", JVET_BJUT_TQ6, TQ5_SOLO_ID);
#endif
#elif TQ5_STANDALONE
  fprintf(stdout, "Current + TQ5''')
 if p=='VLCReader.cpp':
    key='    msg(INFO, "Current + TQ5 F%d E10=0 identity=0x%04X\\n", JVET_BJUT_TQ5, TQ5_SOLO_ID);'
    rep(key,'''#if JVET_BJUT_TQ6
    msg(INFO, "TQ6 S%d E10=0 identity=0x%04X\\n", JVET_BJUT_TQ6, TQ5_SOLO_ID);
#else
'''+key+'\n#endif')
    rep('    msg(INFO, "E10 Light model=', '''#if JVET_BJUT_TQ6
    msg(INFO, "TQ6 S%d E10=%d identity=0x%04X\\n", JVET_BJUT_TQ6, JVET_BJUT_ATG_E10, e10::code(e10::profile));
#endif
    msg(INFO, "E10 Light model=''')
    rep('TQ5 standalone profile mismatch','TQ standalone profile mismatch')
 if p=='TrQuant.cpp':
    s+='\n'+(F/'sir.inc').read_text()
 if p=='TrQuant.h':
    a='  void tq5Project('
    rep(a,'''#if JVET_BJUT_TQ6
  void sirReconstruct(TransformUnit &tu, const CPelBuf &before, PelBuf finalY, const CPelBuf &residual);
#endif
'''+a)
 if p=='AdaptiveLoopFilterEcm.cpp':
    rep('    if (tu->blocks[COMP_Y].valid()) trQuant.tq5Project(*tu, before, base, out);','''#if JVET_BJUT_TQ6
    const auto &area = tu->blocks[COMP_Y];
    if (area.valid())
    {
#if JVET_BJUT_TQ6 == 1
      trQuant.sirReconstruct(*tu, before, out, m_tempBufResi.subBuf(area.pos(),area.size()));
#else
      trQuant.sirReconstruct(*tu, before, out, CPelBuf{});
#endif
    }
#else
    if (tu->blocks[COMP_Y].valid()) trQuant.tq5Project(*tu, before, base, out);
#endif''')
 return s
def prepare(n,g):
 path=root6(n,g)
 assert sha(T5/'TQ5-solo-source.zip')=='baf69827463d3a7af1639ca95c549253a18daa3afe1318b252698bad6f384113'
 assert sha(T5/'TQ5-HHI.zip')=='7e9913f7e58da5f067ea564a2b1980cd4482b2f4c1006d05ae18d95229390398'
 with zipfile.ZipFile(T5/'TQ5-solo-source.zip')as code,zipfile.ZipFile(T5/'TQ5-HHI.zip')as full:
    for key in full.namelist():
        p=key[4:];b=code.read(p)if p.startswith('source/')else full.read(key)
        if p.startswith('source/')and P(p).name in ['TypeDef.h','CommonDef.h','TrQuant.cpp','TrQuant.h','AdaptiveLoopFilterEcm.cpp','encmain.cpp','VLCReader.cpp']:
            b=edit(P(p).name,b.decode(),n,g).encode()
        synced(path/p,b)
 print('ready',path.name,flush=True)
if __name__=='__main__':
 for a in sys.argv[1:]:prepare(int(a[0]),int(a[1]))
