from tables import *
from ranking import rank
from builds import *
from collections import Counter
def training(mode,prefix):
    data=(R/(prefix+'.fit')).read_text().splitlines()
    return [list(map(int,l.split()))for l in data]
def newtables(m,prefix,prev):
 gs,arr=info(m)
 vals=training(m,prefix);i=0;mods=[];active=set()
 for g,st in sorted(gs.items()):
    for j,t in enumerate(st):
        b,p,*r=vals[i];i+=1
        assert len(r)==64 and -1<=b<6
        name=t['kind'];idx=t['index']
        assert (name!='joint' and all(-128<=x<128 for x in r))or all(0<=x<=15 for x in r)
        arr[name][idx]=r
        if b>=0:
            old=t['line'];slots=t['terms'][:];feat,cut=fields[p]
            active.add(feat)
            sym='t'if m==1 else'texture9'
            cond=f'({sym}[{feat}] <= {cut})'
            slots[b]=f'({cond} << {b})' if b else cond
            new=old.replace(t['expr'],' | '.join(slots))
            prev=replace_one(prev,old,new)
            mods.append(dict(mode=m,family=g,table=j,bit=b,removed=t['terms'][b],added=cond))
 assert i==len(vals)
 for name in (['weights']if m==1 else['joint','fullScore']):
    pattern=r'(constexpr (?:int8_t|uint8_t) '+name+r'\[\]\[\d+\] = \{\n)(.*?)(\n\};)'
    out=[]
    for row in arr[name]:
        if name=='joint':row=[a+(b<<4)for a,b in zip(row[:32],row[32:])]
        out.append('  {'+','.join(map(str,row))+'},')
    prev,n=re.subn(pattern,lambda f:f[1]+'\n'.join(out)+f[3],prev,flags=re.S);assert n==1
 if m==3:
    def prune(mt):
        v=mt[0]
        while True:
            old=v
            for k in re.findall(r'    const uint16_t (q\d+)=',v):
                if len(re.findall(r'\b'+k+r'\b',v))==1:
                    v=re.sub('    const uint16_t '+k+'=.*?;\n','',v)
            if v==old:return v
    index=prev.index('unsigned State::additive(')
    prev=prev[:index]+re.sub('  case [0-9]+:.*?(?=  case |  default:)',prune,prev[index:],flags=re.S)
 return prev,mods,active
def putsrc(where,name,txt):
    path=where/'Lib'/name
    if not path.exists()or path.read_bytes()!=txt.encode():put(path,txt)
def source_pack(p1,p3,where):
    if not where.exists():shutil.copytree(orig.parent,where)
    def get(n):return (orig/n).read_text()
    x=get('CommonLib/CommonDef.h');a=x.index('constexpr const char *revision = profile');b=x.index('constexpr int encoderMode()',a)
    x=x[:a]+'''constexpr const char *revision = profile == 1 ? "VRM-L-M1" : profile == 2 ? "W1" : "J3-Add-M1";
// One normative identity per group, independent of picture order and buffering.
constexpr unsigned identity = profile == 1 ? 0xA301u : profile == 2 ? 0x5D01u : 0xB501u;
constexpr unsigned code(unsigned m) { return m == profile ? identity : 0; }
constexpr unsigned fromCode(unsigned id) { return id == identity ? profile : 0; }
'''+x[b:]
    putsrc(where,'CommonLib/CommonDef.h',x)
    x=get('CommonLib/SequenceParameterSet.h');a=x.index('  // Use only signalled SPS data.');b=x.index('#endif',a)
    putsrc(where,'CommonLib/SequenceParameterSet.h',x[:a]+x[b:])
    x=get('DecoderLib/VLCReader.cpp')
    x=replace_one(x,'e10::fromCode(uiCode, pcSPS->e10RaSampling())','e10::fromCode(uiCode)')
    x=replace_one(x,'    const bool ra = pcSPS->e10RaSampling();\n','')
    x=replace_one(x,'ra ? "RA" : "LB"','"unified"')
    x=replace_one(x,'e10::code(pcSPS->m_e10Mode, ra)','e10::code(pcSPS->m_e10Mode)')
    putsrc(where,'DecoderLib/VLCReader.cpp',x)
    x=replace_one(get('EncoderLib/VLCWriter.cpp'),'e10::code(pcSPS->m_e10Mode, pcSPS->e10RaSampling())','e10::code(pcSPS->m_e10Mode)')
    putsrc(where,'EncoderLib/VLCWriter.cpp',x)
    x=get('CommonLib/TypeDef.h')
    a=x.index('// E10 Light / J3-Add.');b=x.index('#define JVET_BJUT_ATG_E10 3',a)
    x=x[:a]+'''// E10-M1. Rebuild the encoder and decoder with the same selection.
// 0 retrained Current, 1 VRM-L-M1 (temporal), 2 W1 (unchanged),
// 3 J3-Add-M1 (pure additive, default). One model per group for all pictures.
// SPS identities are 0xA301, 0x5D01 and 0xB501 respectively.
'''+x[b:]
    putsrc(where,'CommonLib/TypeDef.h',x)
    x,u,k1=newtables(1,p1,source);x,v,k3=newtables(3,p3,x)
    x=replace_one(x,'unsigned jointCode(bool reordered) { return reordered ? 0xB421u : 0xB401u; }\n','')
    x=x.replace('VRM-L     Temporal scores','VRM-L-M1  Temporal scores').replace('J3-Add    Joint additive scores','J3-Add-M1 Joint additive scores')
    assert source.split('#elif JVET_BJUT_ATG_E10 == 2')[1].split('#elif JVET_BJUT_ATG_E10 == 3')[0]==x.split('#elif JVET_BJUT_ATG_E10 == 2')[1].split('#elif JVET_BJUT_ATG_E10 == 3')[0]
    putsrc(where,'CommonLib/E10Models.inl',x)
    h=get('CommonLib/Contexts.h')
    h=h.replace('  bool reordered = false;', '''  uint8_t distance = 0;
  uint8_t arrangement = 0;
  uint8_t qualityGap = 0;
  uint8_t span = 0;
  uint8_t intra = 0;''')
    h=h.replace("  bool ready = false;\n};","  bool ready = false;\n};")
    putsrc(where,'CommonLib/Contexts.h',h)
    x=rank(unified(get('CommonLib/ContextModelling.cpp'),set()))
    x=replace_one(x,'  return pair;\n}\n\n// A collocated MV', '''  // Compute reference geometry once per slice or entropy reset. The same
  // rules apply to all lists. No decision uses the SPS reorder limit.
  if (pair.primary)
  {
    const Picture &p = *pair.primary;
    pair.distance = uint8_t(bits(unsigned(distance(&p))));
    pair.qualityGap = uint8_t(std::clamp(64 + sl.m_iSliceQp - p.m_slices.front()->m_iSliceQp, 0, 159));
    pair.intra = p.m_slices.front()->isIntra() ? 2 : 1;
    if (pair.secondary)
    {
      pair.arrangement = (p.m_poc < sl.m_poc) != (pair.secondary->m_poc < sl.m_poc) ? 2 : 1;
      pair.span = uint8_t(bits(unsigned(std::abs(int64_t(pair.secondary->m_poc) - p.m_poc))));
    }
  }
  return pair;
}

// A collocated MV''')
    x=replace_one(x,'t[12]=e10::bits(unsigned(std::abs(int64_t(sl.m_poc)-p->m_poc)));','''t[12]=refs.distance;
  t[27]=refs.arrangement;t[28]=refs.qualityGap;t[29]=refs.span;
  t[31]=refs.intra;''')
    x=replace_one(x,'      best = int(base);','      best = int(base);\n      if (base == span) break;  // An exact endpoint cannot be improved.')
    assert not (k1|k3)-{12,27,28,29,31}
    assert 'reordered'not in x
    putsrc(where,'CommonLib/ContextModelling.cpp',x)
    if u+v:save(where.parent/'changes.csv',u+v)
    print(p1,p3,len(u),len(v),k1,k3,flush=True)
if __name__=='__main__':source_pack(*sys.argv[1:3],R/sys.argv[3]/'source')
