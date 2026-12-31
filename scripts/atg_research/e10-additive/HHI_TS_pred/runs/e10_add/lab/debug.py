from link import *
s=P('g3/source/Lib/CommonLib/Contexts.cpp').read_text()
s=s.replace('namespace e10 {\nunsigned jointCode', '''namespace e10 {
static uint16_t expected[322];
static int idx=0;
static void compare(unsigned k,int val, unsigned g){
 if(expected[k]!=val){
    fprintf(stderr, "mismatch index %d family %u field %u got %d wanted %d ctx %d r %d\\n",idx,g,k,val,expected[k],expected[0],expected[1]);
    std::abort();
 }
}
unsigned jointCode''')
s=s.replace('  const auto a = point(*this, c, m, raw);','''  static FILE *fp=fopen("reference.dat","rb");
  if(fread(expected,2,322,fp)!=322)std::exit(0);
  ++idx;compare(0,c,g);compare(1,raw,g);
  const auto a = point(*this, c, m, raw);''')
start=s.index('unsigned State::additive')
tail=s[start:]
tail=re.sub(r'(const uint16_t q(\d+)=[^\n]+\n)',r'\1    compare(\2,q\2,g);\n',tail)
tail=tail.replace('return finish(raw, (d0 + d1) + (d2 + d3));','compare(320,finish(raw,(d0+d1)+(d2+d3)),g);return expected[320];')
P('diag/debug.cpp').write_text(s[:start]+tail)
link('g3',[compile_obj('g3','diag/debug.cpp',opt='-O1')],'diag/dec')
