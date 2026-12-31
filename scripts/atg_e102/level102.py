"""Causal prefix: specialize address set before bin decoding. Both budgets read the same score bank."""
from compact import *
from deploy_compact import readrule
import re
def fast(src):
    # A comparison <=t against clip(x,0,65535) is equivalent to x<=t if 0<=t<65535.
    # Inline single-use terminal clips. Do not touch sources of derived features.
    def fold(m):
        v=m[1]
        if len(re.findall(r'\b'+v+r'\b',src))!=2 or not re.search(r'\b'+v+r'<=\d+',src):return m[0]
        return '    const int '+v+'=int('+m[2]+');'
    return re.sub(r'    const uint16_t (q\d+)=uint16_t\(clip\((.*)\)\);',fold,src)
def create(tag,model):
    if (R/tag/'decoded.csv').exists():return
    emit(tag,'Scale',model,False)
    code=common/'E102Engine.cpp';s=(W/code).read_text()
    md=R/'Scale'/model
    spec=json.loads((md.parent/'plan.json').read_text())
    assert sha(md/'rules')==spec['profiles'][model]
    z=(md/'rules').read_text().splitlines();assert int(z[0])==0
    # A coefficient prefix and its address tests are shared with the full model.
    start=s.index('unsigned State::request')
    low=s[start:s.index('} // namespace e102',start)].replace('::request','::limited')
    counts=[]
    for g,v in enumerate(z[1:]):
        a,b=map(int,v.split());assert a==b
        k,_,_,ls=readrule(md/f'{g}.code')
        assert len(ls)>=a and all(any(d)for _,_,_,d in ls)
        mark=f'  case {g}: {{\n'
        idx=low.index(mark)+len(mark);end=low.index('\n  }',idx)
        chunk=low[idx:end]
        sel=re.findall(r'^    d\+=part<.+$',chunk,re.M)
        assert len(sel)==len(ls)
        if a:
            payload='\n'.join(sel[:a])
            cut=chunk.index('    int d=')
            for row in reversed(chunk[:cut].splitlines()):
                key=re.search(r'(q\d+)=',row)[1]
                if re.search(r'\b'+key+r'\b',payload):payload=row+'\n'+payload
            payload=payload.replace(sel[0],'    int d='+str(sum(x[0]for x in ls[:a]))+';\n'+sel[0])
            payload+='\n'+chunk.splitlines()[-1]
        else:payload='    slot=-1;return raw;'
        low=low[:idx]+payload+low[end:]
        counts.append(a)
    core=s[start:s.index('} // namespace e102',start)]
    s=s[:start]+fast(low)+'\n'+fast(core)+s[s.index('} // namespace e102',start):]
    put(code,s)
    state=dest/'State.h'
    h=(W/state).read_text().replace('  unsigned request(','''  unsigned limited(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  unsigned run(unsigned ctx,unsigned raw,const BinProbModel_Std& prob) {
    if (a.qp>0 && a.qp<=94) {
      if (families[ctx]==12) { slot=-1;return raw; }
      return limited(ctx,raw,prob);
    }
    return request(ctx,raw,prob);
  }
  unsigned request(''')
    assert counts[12]==0
    put(state,h)
    for side in ['Encoder','Decoder']:
        path=P('source/Lib')/(side+'Lib')/('Bin'+side+'.cpp')
        raw=(W/path).read_text()
        put(path,raw.replace('path.request(ctxId,raw,probModel)','path.run(ctxId,raw,probModel)'))
    write(R/tag/'prefix.txt',' '.join(map(str,counts))+'\n')
    sync()
    with (R/('build'+tag+'.log')).open('wb')as f:subprocess.run(['make','-j'],cwd=W,env=dict(clean(),HHI_JOBS='5'),stdout=f,stderr=f,check=True)
    finish(tag)
if __name__=='__main__':create('W1','slow')
