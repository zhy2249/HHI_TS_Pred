from host import *
def reduce_cost(plus,pl):
 # Same optimization for the split-only reference and every split-only candidate.
 dr=plus/'source/Lib/CommonLib';h=dr/'CommonDef.h'
 sole=['1' if q['scope']=='0' else '0' for q in pl];assert len(sole)==214
 s=h.read_text()
 s=replace(s,'inline constexpr uint16_t acquisition[limit+1]', '''// Split-only modes have no consumer for coefficient-cursor side data.
inline constexpr uint8_t splitOnly[limit+1]={0,'''+','.join(sole)+'''};
inline constexpr uint16_t acquisition[limit+1]''')
 s=replace(s,'return (acquisition[m]&flags)!=0;', 'return (acquisition[m] & flags & (splitOnly[m] ? ~unsigned(K) : ~0u))!=0;')
 put(h,s)
 f=dr/'ContextModelling.cpp';s=f.read_text()
 s=replace(s,'  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);','''  // A SplitFlag bin is legal only when both no-split and some split are legal.
  // No other syntax reads these observations in a split-only mode.
  if (splitOnly[s.mode] && !(canSpl[0] && (canSpl[1]||canSpl[2]||canSpl[3]||canSpl[4]||canSpl[5]))) return;
  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);''')
 put(f,s)
 f=dr/'Contexts.h';s=f.read_text()
 s=replace(s,'    const unsigned item=fd2::partid','''    // The raw base history and any selected trail still advance after this return.
    if (splitOnly[mode] && c>=10) return raw;
    const unsigned item=fd2::partid''')
 put(f,s)
 # Give the 30-table reference the exact same specialized split dispatch.
 # All probabilities for the reference must still match the original bitstream.
 f=dr/'E10Models.inl';s=f.read_text()
 tar='  switch(mode) {\n  case 9: // T1\n'
 s=replace(s,tar,'''  switch(mode) {
  case 3: // C reference
    return crossSplit<0,0,0x3FFFFFFFu,0,0,495>(c,raw,m);
  case 9: // T1
''')
 put(f,s)
 f=dr/'CommonDef.h';s=f.read_text();t=s.index('inline constexpr uint8_t familyRoute');lines=s[t:].splitlines(keepends=True)
 assert lines[4].startswith('  {3,0,0,') and lines[4].count('0')==20
 lines[4]=lines[4].replace('{3,','{4,',1)
 put(f,s[:t]+''.join(lines))

