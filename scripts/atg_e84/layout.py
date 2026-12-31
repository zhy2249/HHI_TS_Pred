"""Factor out four table queries and store the signed responses as registers."""
import sys,re,concurrent.futures
from pathlib import Path
from entropy import gen,link
def change(out,mode):
    gen(out,'P'+('T' if 'T' in mode else ''))
    b=out/'Atg82.h'
    h=out/'Atg83Direct.h'
    unit=out/'BinDecoder.cpp'
    x=b.read_text();y=h.read_text();s=unit.read_text()
    if 'V' in mode:
        # A correction lives in exactly one packed word, with the tag in bits 8..31.
        prefix=x[x.index('  const uint64_t ix ='):x.index('  const int extra =',x.index('  const uint64_t ix ='))]
        tail=prefix[prefix.index('  const int d ='):]
        emit='''struct Edges84
{
  int e0,e1,e2,e3,d;
  static Edges84 get(const State &p, unsigned c) {
'''+prefix+'''  return {e0,e1,e2,e3,d};
  }
};
'''
        x=x.replace('static unsigned family6(',emit+'static unsigned family6(')
        for k in (6,10,12,13,16):
            begin=x.index(f'static unsigned family{k}(');end=x.index('\n}',begin)+2
            body=x[begin:end].replace(f'family{k}(',f'fast{k}(Edges84 z,')
            body=body.replace(prefix,'  [[maybe_unused]] const auto [e0,e1,e2,e3,d]=z;\n')
            x=x[:begin]+body+'\n'+x[begin:]
            y=y.replace(f'family{k}(p,c,q,g)',f'fast{k}(z,p,c,q,g)')
        y=y.replace(prefix,'  [[maybe_unused]] const auto [e0,e1,e2,e3,d]=z;\n')
        y=y.replace('unsigned decision(State &p,','unsigned decision(Edges84 z,State &p,')
        y=y.replace('unsigned row83(State &p,','unsigned row83(Edges84 z,State &p,')
        y=y.replace('decision(p,c,q,g,pending)','decision(z,p,c,q,g,pending)')
        s=s.replace('    const unsigned q = probModel.state_est();','    const auto edges=Atg82::Edges84::get(path,ctxId);\n    const unsigned q = probModel.state_est();')
        s=s.replace('Atg83Direct::row83(path','Atg83Direct::row83(edges,path')
    if 'N' in mode:
        # Avoid materializing run conditions twice.
        y=y.replace('  if(c == 1223 && p.a.mask == 8) return project14(p,c,q,0,pending);','')
        y=y.replace('  case 14: {','  case 14: {\n  if (c==1223 && p.a.mask==8) return project14(p,c,q,0,pending);')
        s=s.replace('    const unsigned used = path.mode>=5 ?', '    const unsigned used = __builtin_expect(path.mode>=5,1) ?')
        s=s.replace('  if (usePath82)','  if (__builtin_expect(usePath82,1))')
        y=y.replace('p.mode==6','__builtin_expect(p.mode==6,0)')
    if 'G' in mode:
        # Route conditionally dispatched bins on a predicted direct jump.
        i=y.index('  switch(g)')
        j=y.index('  case 0:',i)
        pre=''
        for k in [13,12,10,6,16]:
            m=re.search(rf'^  case {k}: (return .*?;)$',y,flags=re.M)
            assert m,k
            pre+='  if(g=='+str(k)+') '+m[1]+'\n'
            y=y[:m.start()]+y[m.end()+1:]
        y=y[:i]+pre+y[i:]
    if 'D' in mode:
        x=x.replace('  p.miss=x ? 0 : p.miss+1;', '  p.miss=(p.miss+1)&(x-1u);')
        # Return the hot entropy-only block for the generic implicit template.
        i=s.index('  if (__builtin_expect(usePath82')
        j=s.index('  }\n#endif\n#if JVET_BJUT_ATG_E81',i)
        block=s[s.index('    const unsigned',i):j]
        if 'V' in mode:block=s[s.index('    const auto edges=',i):j]
        s=s[:i]+'''  if (__builtin_expect(usePath82 && path.mode==5,1))
  {
'''+re.sub(r'__builtin_expect\(path.mode>=5,1\) \? ([^:]+::.*?) : Atg82::row\(path,ctxId,q,g\);',r'\1;',block)+'''  }
'''+s[i:]
    unit.write_text(s)
    b.write_text(x);h.write_text(y)
    link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib')])
if __name__=='__main__':
    root=Path(sys.argv[1])
    with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(lambda m:change(root/m,m),sys.argv[2:]))
