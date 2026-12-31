from engine import *
x=get('Lib/CommonLib/ContextModelling.cpp')
def between(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
# Retain the path shared with the original group 3, only computing the requested observation.
x=patch(x,'#if JVET_BJUT_ATG_E10 == 2\nnamespace e10 {','namespace e10 {\n#if JVET_BJUT_ATG_E10 == 3\ninline void splitView','')
x=replace(x,'  const auto nearby = [&](int','  const auto nearby = [&](int') if False else x
x=replace(x,'  const auto nearby = [&](const CodingUnit *u,','  if(p.mode!=2 && p.mode!=3) return;\n  const auto nearby = [&](const CodingUnit *u,')
x=replace(x,'    w = e10::bits(u->block(ch).width);','    w = e10::bits(u->block(ch).width);') 
x=patch(x,'    // Mirror cu_skip_flag','  };\n  nearby(left','    m=0;\n')
x=replace(x,'    unsigned fill;\n    const unsigned band=spanOf(*u,fill);','    if (profile==3) {\n    unsigned fill;\n    const unsigned band=spanOf(*u,fill);')
x=replace(x,'    if (perp<thick)narrow+=size;', '    } else {\n    if (perp<thick)narrow+=size;')
x=replace(x,'    if (residual(*u))act+=size;','    if (residual(*u))act+=size;\n    }')
x=patch(x,'  if(l) {e.left=1+residual','  const auto &x=part.currArea()', '''  if(profile==2) {
    if(l) e.left=1+residual(*l);
    if(u) e.above=1+residual(*u);
  }
''')
# Single-source M reads the reference motion field, never a pixel.
mov=between(x,'  static_assert(MV_FRACTIONAL_BITS_INTERNAL==4);','    if(!transport || !other)continue;')
mov=patch(mov,'    if(!relative && sl.m_sps','    const MotionInfo','')
mov=patch(mov,'  int dx5[5]','  unsigned maxMotion','  unsigned nMotion=0,isIBC=0,bi=0,lic=0,bcw=0;\n')
tail=between(x,'  t[62]=nMotion','  if(!transport)return;')
mcode='''static void motionOnly(const CodingStructure &cs,const Partitioner &part,const TemporalPair &refs,uint16_t *t)
{
  const auto*p=refs.primary;
  if(!p||!p->m_cs||!p->m_cs->slice||!isLuma(part.chType))return;
  const auto *other=refs.secondary;
  const auto &rect=part.currArea().Y();
  if (!p->m_cs->area.Y().contains(rect)) return;
  int x=rect.x,y=rect.y,w=rect.width,h=rect.height;
  t[12]=refs.distance;
  const auto log2p=[](unsigned a){return bits(a);};
  const unsigned a0=bits(w)+bits(h);
'''+mov+'  }\n'+tail+'''  t[58]=uint16_t(64+t[68]-t[72]);
}
'''
# Keep unaligned measurements independent of the optional motion path.
x=x.replace('uint16_t *t,bool rich,bool relative,bool transport)','uint16_t *t,bool transport)')
x=x.replace('  if(!rich)return;','')
x=x.replace('  if(!transport || !p->m_cs','  if(!p->m_cs')
x=x.replace('    if(!relative && sl.m_sps->m_tempPartPredEnabledFlag){','    if(false){')
x=patch(x,'    if(false){','    const MotionInfo','    if(!transport)continue;\n')
x=x.replace('  if(!transport)return;','')
x=x.replace('  if(minDepth!=255){t[57]=minDepth;t[58]=maxDepth;t[59]=maxDepth-minDepth;t[60]=depSum;t[61]=depSum+5*a0;}','')
x=x.replace('unsigned minDepth=255,maxDepth=0,depSum=0,nMotion=0','unsigned nMotion=0')
x=x.replace('     const bool displaced=u!=0||v0!=0;', '''     variation+=std::abs(s-int(t[0]));
     texture+=std::abs(s1-int(t[0]));
     cold.push(f);
     if(!transport)continue;
     const bool displaced=u!=0||v0!=0;''')
x=x.replace('     source.push(held-s);\n     variation+=std::abs(s-int(t[0]));\n     texture+=std::abs(s1-int(t[0]));\n     cold.push(f);','     source.push(held-s);')
x=x.replace('  t[122]=local.sad;','  if(!transport)return;\n  t[122]=local.sad;')
x=x[:x.index('#if JVET_BJUT_ATG_E10 == 1\nvoid enterNode')]+mcode+'''
void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
               const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above)
{
  if (s.mode==1 || s.mode==9 || s.mode==12) {
    s.seenNode=true;
    s.a.qp=cs.slice->m_iSliceQp+64;
    return;
  }
  splitView(s,cs,part,canSpl,left,above);
  if (s.mode==2 || s.mode==3) {
    readNeighbours(s.evidence,left,above,cs,part);
    return;
  }
  if(s.mode==8 || s.mode==10) return;
  if (!s.refs.ready) s.refs=selectReferences(*cs.slice);
  auto *t=s.texture9;
  std::fill_n(t,144,uint16_t(0));
  if(!s.refs.primary) return;
  switch(s.mode){
    case 4:
      sampleBase(cs,part,s.refs,t,false);
      if (t[32]) {
        unsigned area=t[36]-bits(t[1]);
        t[44]=t[32]+3*area;t[45]=t[33]+3*area;
        t[46]=t[34]+3*area;t[47]=t[35]+3*area;
        t[61]=t[34]+256-int(t[35]);
      }
      break;
    case 5: query6(s.refs.primary,part,t);break;
    case 6: motionOnly(cs,part,s.refs,t);break;
    case 7: sampleBase(cs,part,s.refs,t,true);break;
    case 11:
      if(!s.refs.primary->m_cs->area.Y().contains(part.currArea().Y()))return;
      t[12]=s.refs.distance;t[27]=s.refs.arrangement;t[28]=s.refs.qualityGap;
      t[29]=s.refs.span;t[31]=s.refs.intra;break;
  }
}
} // namespace e10
#endif
'''
x=x.replace("  std::fill_n(t,rich?74:25,uint16_t(0));","")
save('Lib/CommonLib/ContextModelling.cpp',x)
