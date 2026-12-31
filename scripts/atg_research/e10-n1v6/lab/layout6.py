from scope6 import *
gridcond='#if JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3'
newcond='#if JVET_BJUT_ATG_E10 == 3 && JVET_BJUT_N1_GRID'
gridbody='''struct Map6 {
  int poc=-99999;
  int stride=0,lines=0;
  std::vector<uint8_t> cells;
  template<int Bits> size_t pitch() const {
    static_assert(Bits==8||Bits==4||Bits==2,"invalid tag precision");
    return (size_t(stride)*Bits+7)/8;
  }
  template<int Bits,class P> void init(const P&pic){
    poc=pic.m_poc;
    stride=(pic.getPicWidthInLumaSamples()+3)/4;
    lines=(pic.getPicHeightInLumaSamples()+3)/4;
    cells.assign(pitch<Bits>()*lines,0);
  }
  template<int Bits,class Rect> void store(const Rect&q,uint8_t label){
    constexpr unsigned per=8/Bits,mask=(1u<<Bits)-1;
    unsigned lo=unsigned(q.x)>>2,hi=std::min(unsigned(stride),(unsigned(q.x)+q.width+3)>>2);
    if(lo>=hi)return;
    const uint8_t spread=uint8_t((label&mask)*(255u/mask));
    for(unsigned v=unsigned(q.y)>>2;v<std::min(unsigned(lines),(unsigned(q.y)+q.height+3)>>2);++v){
      auto*row=cells.data()+size_t(v)*pitch<Bits>();
      unsigned u=lo;
      const auto set=[&](unsigned x) {
        unsigned b=(x%per)*Bits;
        auto& z=row[x/per];
        z=uint8_t((z&~(mask<<b))|((unsigned(label)&mask)<<b));
      };
      while(u<hi && (u%per)){set(u);++u;}
      if(u+per<=hi){
        std::fill(row+u/per,row+hi/per,spread);
        u=(hi/per)*per;
      }
      while(u<hi){set(u);++u;}
    }
  }
  template<int Bits> unsigned get(int x,int y)const{
    if(x<0||y<0||x/4>=stride||y/4>=lines)return 0;
    constexpr unsigned per=8/Bits,mask=(1u<<Bits)-1;
    unsigned u=unsigned(x)/4;
    return (cells[size_t(y/4)*pitch<Bits>()+u/per]>>((u%per)*Bits))&mask;
  }
};
'''
def picture():
 s=(oldcm/'Picture.h').read_text()
 return (s[:s.index('struct Map6 {')]+gridbody+s[s.index('} // namespace e10'):]).replace(gridcond,newcond)
def substitutions(s,first,last,body):
 n=s.index(first);return s[:n]+body+s[s.index(last,n):]
def armfront(i):
 s=(oldcm/'ContextModelling.cpp').read_text()
 m=mask(i);b=width(i);z=rd(meta/'grid.json');assert z['cut']==[8,11]and z['centres']==[7,10,13]
 start=s.rindex('inline void splitView');s=s[:start]+f'''// N1-V6. The dictionary and label precision are fixed at build time.
namespace {{
constexpr unsigned n1Features = {m&15};
constexpr unsigned n1Bits = {b};
}}
'''+s[start:]
 s=s[:start]+replace(s[start:],'    // Mirror cu_skip_flag','    if constexpr(!(n1Features&2))return;\n    // Mirror cu_skip_flag')
 n=s.index('inline void contact(',start);p0=s[:n];q=s[n:]
 q=substitutions(q,'    ++e.pieces[edge];','    unsigned fill;', '    if constexpr(n1Features&1) {\n'+q[q.index('    ++e.pieces[edge];'):q.index('    unsigned fill;')]+'    }\n')
 q=replace(q,'    unsigned fill;\n    const unsigned band=spanOf(*u,fill);','    if constexpr(n1Features&2) {\n    unsigned fill;\n    const unsigned band=spanOf(*u,fill);')
 q=replace(q,'''    if (perp<thick)narrow+=size;
    if (u->skip)skip+=size;
    if (residual(*u))act+=size;''','''    if (residual(*u))act+=size;
    }
    if constexpr(n1Features&1) {
      if (perp<thick)narrow+=size;
      if (u->skip)skip+=size;
    }''')
 q=substitutions(q,'  if(l) {e.left=','  contact(e,0,l,cs,part);','')
 q=substitutions(q,'  e.dep=cs.slice->m_depQuantEnabledIdc;','}\n#endif','')
 s=p0+q
 begin=s.index('// One byte per 4x4 luma support.')
 end=s.index('// Both pixels and CU labels',begin)
 if b:
  t=s[begin:end].replace('// One byte per 4x4 luma support. Store only after the entire CU has been parsed.','// Store a packed tag per 4x4 luma support after the whole CU has been parsed.')
  if b<8:
   expr='uint8_t(area)' if b==4 else 'uint8_t(1u+(area>8)+(area>11))'
   t=substitutions(t,'  if(cu.skip)return','}\ninline void queryLabels',f'  return {expr};\n')
   num='key' if b==4 else '(key ? 4+3*key : 0)'
   t=substitutions(t,'  unsigned minA=', '  const unsigned now=', '  unsigned minA=16,maxA=0,sumA=0,small=0,large=0,cnt=0,ax[4]{};\n')
   t=replace(t,'    unsigned key=map.get(cx,cy),area=key>>4,cls=key&15;',f'    unsigned key=map.get<n1Bits>(cx,cy),area={num};')
   t=substitutions(t,'    unsigned freq=cls','    minA=std::min','')
   t=substitutions(t,'    ia+=cls','  if(!cnt)return;', '''    if(k<4)ax[k]=area;
    else{t[74]=area;t[75]=32+now-area;}
  }
''')
   t=substitutions(t,'  t[93]=ia;', '}\nvoid capture','')
  t=t.replace('map.get(cx,cy)','map.get<n1Bits>(cx,cy)').replace('m.init(*pic)','m.init<n1Bits>(*pic)').replace('m.store(cu.Y(),','m.store<n1Bits>(cu.Y(),')
  s=s[:begin]+t+s[end:]
 else:
  s=s[:begin]+s[end:]
  s=substitutions(s,'inline void query6(','inline void sampleBase(','')
 begin=s.rindex('  splitView(s,cs,part,canSpl,left,above);')
 end=s.index('\n}\n#endif',begin)
 body=''
 if m&3:body+='  splitView(s,cs,part,canSpl,left,above);\n  readNeighbours(s.evidence,left,above,cs,part);\n'
 if m&12:
  body+='''  if (!s.refs.ready) s.refs = selectReferences(*cs.slice);
  auto*t=s.texture9;
'''
  if m&8:
   body+='  std::fill_n(t,144,uint16_t(0));\n  sampleBase(cs,part,s.refs,t,true,true,true);\n'
  if b:
   if not m&8:body+='  std::fill_n(t+74,'+str(32 if b==8 else 15)+',uint16_t(0));\n'
   body+='  query6(s.refs.primary,part,t);\n'
  if m&8:body+='  projectScale(t);\n'
 if not m&12:
  s=s[:begin]+body+s[end:]
  return substitutions(s,'// Both pixels and CU labels','void enterNode(State& s,const CodingStructure&cs,Part','#if JVET_BJUT_ATG_E10 == 3\n')
 if not m&8:
  s=substitutions(s,'// A collocated MV is indexed','inline void query6(','')
  s=substitutions(s,'inline void sampleBase(','void enterNode(State& s,const CodingStructure&cs,Part','#if JVET_BJUT_ATG_E10 == 3\n')
  begin=s.rindex('  splitView(s,cs,part,canSpl,left,above);');end=s.index('\n}\n#endif',begin)
 return s[:begin]+body+s[end:]
def binunit(enc,h):
 name0='EncoderLib/BinEncoder'if enc else'DecoderLib/BinDecoder'
 s=(src/'Lib'/(name0+'.cpp')).read_text()
 return s if h else replace(s,'  if (path.mode) path.advance(ctxId, raw, row, bin);','  // No history in this N1 profile.')
def basefiles(has):
 dic={}
 for v in ['Picture.h','Picture.cpp','TypeDef.h','../DecoderLib/CABACReader.cpp','../EncoderLib/CABACWriter.cpp','../DecoderLib/VLCReader.cpp','../../App/EncoderApp/encmain.cpp']:
  key=(oldcm/v).resolve().relative_to(src.resolve()).as_posix()
  s=(oldcm/v).read_text().replace('N1-V5','N1-V6')
  if v=='Picture.h':s=picture()
  elif v=='TypeDef.h':s=replace(s,'// N1-V6. Self-contained two-bank split predictor. 0 = retrained Current.',f'// N1-V6. This package is self-contained. Set JVET_BJUT_ATG_N1 to 0 for Current.\n// Internal layout, fixed by the selected model.\n#define JVET_BJUT_N1_GRID {int(has)}')
  elif 'Picture.cpp'in v or '/CABAC'in v:s=s.replace(gridcond,newcond)
  dic[key]=s
 return dic
def basepath(i):return proj if width(i)else root/'plain'
def initbase(ref,i):
 if ref!=proj:
  ref.mkdir(exist_ok=True)
  for v in ('cmake','cfg','models','scripts','tests','thirdparty'):
   shutil.copytree(proj/v,ref/v,dirs_exist_ok=True)
  for v in ('CMakeLists.txt','Makefile','COPYING','README.md','CMakePresets.json'):shutil.copy2(proj/v,ref/v)
  shutil.copytree(src,ref/'source',dirs_exist_ok=True)
 for k,v in basefiles(bool(width(i))).items():put(ref/'source'/k,v)
 put(ref/'source/Lib/CommonLib/ContextModelling.cpp',armfront(i))
 put(ref/'source/Lib/CommonLib/E10Models.inl',(oldcm/'E10Models.inl').read_text().replace('V5-38-CoverageY','V6-work').replace('0x9c26u','0xbbffu'))
def basebuild(i):
 folder=basepath(i);initbase(folder,i)
 r=run(['make','-j'],folder,'initial',env={'HHI_JOBS':'2'})
 log('built',i,r)
if __name__=='__main__':
 for i in [31,27]:basebuild(i)

