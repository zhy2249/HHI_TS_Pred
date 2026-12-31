"""S9 controller. No model fit or profile decision after reading the validation-only windows."""
from foundation import *
base=r/'versions/S8/HHI'
lib='source/Lib/'
com=lib+'CommonLib/'
names={14:'pressure',15:'early',16:'adaptive',17:'node64'}
def old(k):return (base/k).read_text()
def write9(k,s):
    p=w/k
    if p.is_file():assert p.read_text()in [old(k),s],k
    p.write_text(s)
def edit(k,actions):
    s=old(k)
    for a,b in actions:
        assert s.count(a)==1,(k,a)
        s=s.replace(a,b)
    write9(k,s)
def prepare():
    for line in (base/'E9-SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ',1);assert sha(base/k)==h,k
    edit(com+'Atg85Config.h',[('profiles=13;','profiles=17;'),('JVET_BJUT_ATG_E9 > 13','JVET_BJUT_ATG_E9 > 17'),('JVET_BJUT_ATG_E9 10','JVET_BJUT_ATG_E9 14'),('revision[]="S8"','revision[]="S9"')])
    edit(com+'AtgPath.h',[('  uint16_t texture9[144]{};', '''  uint16_t texture9[144]{};
  // Reset with the substream. Tier 1 is the fallback before the first split visit.
  struct LocalBudget {
    uint32_t address=~0u;
    unsigned visits=0, fine=0, previous=0, issued=0, tier=1;
    void enter(unsigned mode,unsigned x,unsigned y,unsigned area) {
      const uint32_t cell=(x>>7)+((y>>7)<<16);
      if(address!=cell) {
        previous=fine;
        address=cell;
        visits=fine=issued=0;
      }
      const bool broad=area>=256, coarse=visits<16 || broad;
      const bool regular=visits<64 && fine<24;
      switch(mode){
        case 25: tier=regular ? 3:1; break;
        case 26: tier=(coarse && issued<32) ? 3:1; break;
        case 27: tier=(regular && (previous<48 || coarse)) ? 3:5; break;
        default: tier=visits<64 ? 3:1; break;
      }
      ++visits;
      fine+=!broad;
      issued+=tier==3;
    }
  } budget9;''')])
    for path in ('EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp'):
        edit(lib+path,[('    if (path83.mode>=Atg9::first) Atg9::sample(cs,partitioner,path83.texture9,path83.mode);','''    if (path83.mode>=Atg9::first)
    {
      unsigned sampleMode=path83.mode;
      if (sampleMode>=25)
      {
        const auto &block=partitioner.currArea().block(partitioner.chType);
        path83.budget9.enter(path83.mode,block.x,block.y,block.area());
        sampleMode=path83.budget9.tier==3 ? 23:19;
      }
      Atg9::sample(cs,partitioner,path83.texture9,sampleMode);
    }''')])
    s=old(com+'Atg9Paired.h').replace('if (p.mode==23)','if (p.mode==23 || p.mode>=25)')
    assert 'p.mode>=25' in s
    s=s.replace('  if(!p.a.inter) return relative(p,c,g,r,m,previous,model);','''  if(!p.a.inter) return relative(p,c,g,r,m,previous,model);
  if(p.mode>=25 && p.budget9.tier!=3) {
    if(p.budget9.tier==5 && g>3 && g!=10)return m;
    return relative(p,c,g,r,m,previous,model);
  }''')
    write9(com+'Atg9Paired.h',s)
    edit(com+'Atg85.h',[('    if (p.mode>=Atg9::first) return Atg9::project(p,c,g,r,q,previous,model);','''    if (p.mode>=19 && (g==12 || g==13)) return q;
    if (p.mode>=Atg9::first) return Atg9::project(p,c,g,r,q,previous,model);''')])
    s=old(com+'Atg9Observe.h')
    a=s.index('  static_assert(MV_FRACTIONAL_BITS_INTERNAL');b=s.index('  for(int k=0;k<5;k++){',a)
    c=s.index('    const int base=p->m_poc-slice5',b);d=s.index('  const auto get5=',c)
    head=s[a:b]
    core=s[c:d].replace('slice5->getRefPOC(l,ix)','slice5->getRefPOC(idx,ix)').replace('dx5[k]','dx5[j]').replace('dy5[k]','dy5[j]').replace('info.mv[l].getHor()','mvx').replace('info.mv[l].getVer()','mvy')
    s=s[:a]+s[d:]
    s=s.replace('  unsigned minDepth=255,',head+'  unsigned minDepth=255,')
    end='''       t[55]=info.interDir;t[56]=info.refIdx[idx]+1;
    }
'''
    assert s.count(end)==1
    # This is the end of the original loop, so no stale skip or IBC vector can be used here.
    s=s.replace(end+'  }\n',end+'''    if(!transport || !other)continue;
    const int ix=info.refIdx[idx];
    if(ix>=slice5->m_numRefIdx[idx])continue;
'''+core)
    assert 'int ix=info.refIdx[idx]'in s and s.count('getMotionInfo(')==1
    s=s.replace('const int u=dx5[g],v0=dy5[g],s=get5(v,sx,sy),s1=get5(b1,sx,sy);','const int u=dx5[g],v0=dy5[g],s=v.buf[sy*v.stride+sx],s1=b1.buf[sy*b1.stride+sx];')
    a=s.index('     int held=get5(');b=s.index('     variation+=',a)
    s=s[:a]+'''     const bool displaced=u!=0||v0!=0;
     const int held=displaced?get5(v,sx+u,sy+v0):s;
     const int aligned=displaced?get5(b1,sx+u,sy+v0):s1;
     local.push(s-aligned);
     centre.push(s-((dx5[4]==u&&dy5[4]==v0)?aligned:get5(b1,sx+dx5[4],sy+dy5[4])));
     along.push(displaced?held-get5(b1,sx+2*u,sy+2*v0):f);
     source.push(held-s);
'''+s[b:]
    write9(com+'Atg9Observe.h',s)
    # Preserve original S8 experiment scripts and inputs.
    files=[t/'node9.cpp',t/'native9b.py',r/'freeze8.json',w/com/'Atg9Observe.h',w/com/'Atg85.h',w/com/'Atg9Paired.h',w/com/'AtgPath.h']
    spec=dict(source='S9',primary=14,secondary=16,modes=names,held=['unseen32','freshB'],training='unchanged S8',hashes={str(p.relative_to(w)):sha(p) for p in files})
    dst=r/'freeze9.json'
    text=json.dumps(spec,indent=2)+'\n'
    if dst.exists():assert dst.read_text()==text
    else:dst.write_text(text)
if __name__=='__main__':prepare()
