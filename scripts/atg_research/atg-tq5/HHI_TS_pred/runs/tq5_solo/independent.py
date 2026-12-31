from pathlib import Path
import zipfile,os,hashlib,sys
A=Path(__file__).resolve().parent
V=A.parent/'atg_tq5';U=A.parents[1];B=U.parent
def edit(name,t,g):
 def rep(x,y):
    nonlocal t
    assert t.count(x)==1,(name,x,t.count(x));t=t.replace(x,y)
 if name=='TypeDef.h':
    rep('#define JVET_BJUT_ATG_E10 3','#define JVET_BJUT_ATG_E10 0')
    rep('#define JVET_BJUT_TQ5 1','#define JVET_BJUT_TQ5 '+str(g))
    rep('// Set the E10 group to 0 to restore retrained Current.', '''// At E10=0 use TQ5=3 or 5 for independent feedback; 0/0 is retrained Current.''')
    rep('#define TQ5_ENABLED (JVET_BJUT_ATG_E10 >= 2 && JVET_BJUT_TQ5)','''#define TQ5_STANDALONE (JVET_BJUT_ATG_E10 == 0 && (JVET_BJUT_TQ5 == 3 || JVET_BJUT_TQ5 == 5))
#define TQ5_ENABLED (TQ5_STANDALONE || (JVET_BJUT_ATG_E10 >= 2 && JVET_BJUT_TQ5))
#if TQ5_STANDALONE
#if !CABAC_RETRAINED_INIT
#error Independent TQ5 requires retrained Current
#endif
#define TQ5_SOLO_ID (0xD600u + JVET_BJUT_TQ5)
#endif''')
 if name=='SequenceParameterSet.h':
    rep('  unsigned             m_e10Mode { 0 };','''  unsigned             m_e10Mode { 0 };
#elif TQ5_STANDALONE
  bool                 m_tq5Standalone { false };''')
    rep('  int                  m_numPredSign { 0 };','''#if TQ5_ENABLED
  bool tq5Active() const
  {
#if TQ5_STANDALONE
    return m_tq5Standalone;
#else
    return m_e10Mode != 0;
#endif
  }
#endif
  int                  m_numPredSign { 0 };''')
 if name in ['DecLib.cpp','EncGOP.cpp']:
    assert t.count('m_e10Mode')==2
    t=t.replace('m_e10Mode != 0','tq5Active()').replace('m_e10Mode &&','tq5Active() &&')
 if name=='EncLib.cpp':
    rep('  sps.m_e10Mode = unsigned(pathMode);','''  sps.m_e10Mode = unsigned(pathMode);
#elif TQ5_STANDALONE
  sps.m_tq5Standalone = true;''')
 if name=='VLCWriter.cpp':
    rep('  sps_extension_flags[7] = pcSPS->m_e10Mode != 0;', '''  sps_extension_flags[7] = pcSPS->m_e10Mode != 0;
#elif TQ5_STANDALONE
  sps_extension_flags[7] = pcSPS->m_tq5Standalone;''')
    rep('#if JVET_BJUT_ATG_E10\n        if (i == 7)','''#if TQ5_STANDALONE
        if (i == 7)
        {
          xWriteCode(TQ5_SOLO_ID, 16, "tq5_solo_identity");
          continue;
        }
#elif JVET_BJUT_ATG_E10
        if (i == 7)''')
 if name=='VLCReader.cpp':
    rep('  pcSPS->m_e10Mode = 0;','''  pcSPS->m_e10Mode = 0;
#elif TQ5_STANDALONE
  pcSPS->m_tq5Standalone = false;''')
    rep('#if JVET_BJUT_ATG_E10\n          CHECK(bSkipTrailingExtensionBits, "ambiguous path SPS extension");','''#if TQ5_STANDALONE
          CHECK(bSkipTrailingExtensionBits, "ambiguous TQ5 SPS extension");
          xReadCode(16, uiCode, "tq5_solo_identity");
          CHECK(uiCode != TQ5_SOLO_ID, "TQ5 standalone profile mismatch");
          pcSPS->m_tq5Standalone = true;
          continue;
#elif JVET_BJUT_ATG_E10
          CHECK(bSkipTrailingExtensionBits, "ambiguous path SPS extension");''')
    rep('#if JVET_BJUT_ATG_E10\n  if (pcSPS->m_e10Mode)','''#if TQ5_STANDALONE
  if (pcSPS->m_tq5Standalone)
    msg(INFO, "Current + TQ5 F%d E10=0 identity=0x%04X\\n", JVET_BJUT_TQ5, TQ5_SOLO_ID);
#elif JVET_BJUT_ATG_E10
  if (pcSPS->m_e10Mode)''')
 if name=='encmain.cpp':
    rep('#if JVET_BJUT_ATG_E10\n  fprintf(stdout, "E10 Light group=', '''#if TQ5_STANDALONE
  fprintf(stdout, "Current + TQ5 F%d E10=0 identity=0x%04X\\n", JVET_BJUT_TQ5, TQ5_SOLO_ID);
#elif JVET_BJUT_ATG_E10
  fprintf(stdout, "E10 Light group=''')
 if name in ['CABACReader.cpp','CABACWriter.cpp']:
    read=name=='CABACReader.cpp'
    obj='m_binDecoder'if read else'm_binEncoder'
    cond='m_binDecoder.path.mode'if read else'm_path'
    row='m_binDecoder.path.memory.last'if read else'm_path->memory.last'
    active='tu.cs->sps->tq5Active()'if read else'isEncoding() && tu.cs->sps->tq5Active()'
    a=t.index('  m_tq5Pic = nullptr;')
    i=t.index('  if ('+cond+' && compID == COMP_Y)',a)
    j=t.index('\n',i)
    t=t[:i]+'#if TQ5_STANDALONE\n  if (compID == COMP_Y && '+active+')\n#else\n'+t[i:j]+'\n#endif'+t[j:]
    i=t.index('      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'if read else'      m_binEncoder.encodeBin(sigFlag, sigCtxId);',a)
    t=t[:i]+'''#if TQ5_STANDALONE && TQ5_MARKS
      // Read only the significance context before the arithmetic update.
      const bool tq5Likely = m_tq5Pic &&
        static_cast<const CtxStore<BinProbModel_Std>&>('''+obj+'''.getCtx())[sigCtxId].state_est() >= 128;
#endif
'''+t[i:]
    rep('      if (!sigFlag && m_tq5Pic && '+row+' >= 128)', '''#if TQ5_STANDALONE
      if (!sigFlag && tq5Likely)
#else
      if (!sigFlag && m_tq5Pic && '''+row+''' >= 128)
#endif''')
 return t
names='TypeDef.h SequenceParameterSet.h DecLib.cpp EncGOP.cpp EncLib.cpp VLCWriter.cpp VLCReader.cpp encmain.cpp CABACReader.cpp CABACWriter.cpp'.split()
def setup(g):
 d=A/f'F{g}';z=B/'TQ5-HHI.zip'
 assert hashlib.sha256(z.read_bytes()).hexdigest()=='7e9913f7e58da5f067ea564a2b1980cd4482b2f4c1006d05ae18d95229390398'
 with zipfile.ZipFile(z)as q:
    for n in q.namelist():
        p=d/n[4:];t=q.read(n)
        if n.startswith('HHI/source/')and p.name in names:t=edit(p.name,t.decode(),g).encode()
        if not p.exists()or t!=p.read_bytes():p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t)
if __name__=='__main__':
 for g in (3,5):setup(g)
