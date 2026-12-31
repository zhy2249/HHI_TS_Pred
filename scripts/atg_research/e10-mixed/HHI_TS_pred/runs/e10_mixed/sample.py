from shared import *
orig=R/'orig/source/Lib'
def replace_one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def unified(x,keys=None):
 x=x.replace('  pair.reordered = sl.m_sps->e10RaSampling();\n','')
 i=x.index('  if (!pair.reordered)');j=x.index('  const Picture *nearest',i)
 x=x[:i]+'  if (sl.isIRAP()) return pair;\n\n'+x[j:]
 x=x.replace('  const auto *slice5=p->m_cs->slice;\n','')
 i=x.index('    int base=0;\n    if (refs.reordered)');j=x.index('    if(info.refIdx[idx]<0)',i)
 x=x[:i]+'''    const int base = motionBaseline(*p, other, info, idx);
    if (!base) continue;
'''+x[j:]
 i=x.index('    if (!refs.reordered)');j=x.index('    const int64_t span=',i)
 x=x[:i]+x[j:]
 field={
 25:'unsigned(sl.m_uiTLayer) + 1',
 26:'unsigned(p->m_temporalId) + 1',
 27:'other ? (int64_t(p->m_poc) - sl.m_poc) * (int64_t(other->m_poc) - sl.m_poc) < 0 ? 2u : 1u : 0u',
 28:'std::clamp(64 + sl.m_iSliceQp - p->m_slices.front()->m_iSliceQp, 0, 159)',
 29:'other ? e10::bits(unsigned(std::abs(int64_t(other->m_poc) - p->m_poc))) : 0u',
 30:'p->m_poc < sl.m_poc ? 1u : 2u',
 31:'p->m_slices.front()->isIntra() ? 2u : 1u'
 }
 extra=''.join('  t[%d] = uint16_t(%s);\n'%(k,v)for k,v in field.items()if keys is None or k in keys)
 if extra:
    x=replace_one(x,'  auto b1=other?other->getRecoBuf(COMP_Y):CPelBuf(v);','  // Descriptors of the two available references, shared by all prediction structures.\n'+extra+'  auto b1=other?other->getRecoBuf(COMP_Y):CPelBuf(v);')
 return x
