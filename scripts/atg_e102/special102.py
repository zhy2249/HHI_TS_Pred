"""W2 specializes per-family address evaluation. Same weights, cut decisions, updates and marker as W1."""
from compact import *
import re
def specialize():
    cp=common/'E102Engine.cpp'
    ref=R/'versions/W1/HHI'/cp
    original=ref.read_text()
    begin=original.index('unsigned State::limited(')
    top=original[:begin].replace('revision[]="W1"','revision[]="W2"')
    s=top+'''
// Each family reads only the view fields that occur in its own addresses.
// An inactive limited group still commits the same nonpredictive path history.
#if defined(__GNUC__) || defined(__clang__)
#define E102_SEPARATE __attribute__((noinline))
#else
#define E102_SEPARATE
#endif
'''
    for name in ['limited','request']:
        txt=original[original.index('unsigned State::'+name+'('):]
        body=txt[txt.index('  const Point a'):txt.index('  switch(g)')]
        body=body.replace('  const unsigned g=families[a.c];','  [[maybe_unused]] const auto& trail=state.trail;\n  [[maybe_unused]] const auto& evidence=state.evidence;').replace('  const auto& p=memory;', '  [[maybe_unused]] const auto& p=state.memory;').replace('this->','state.').replace('*this','state')
        head=txt[:txt.index('  const Point a')]
        vals=[];switch=[]
        for g in range(20):
            mark='  case '+str(g)+': {\n'
            st=txt.index(mark)+len(mark)
            code=txt[st:txt.index('\n  }',st)].replace('this->','state.')
            u=re.search(r'return project<(-?\d+)>\(a.r,d\);',code)
            if not u:
                assert g==12 and name=='limited'
                switch.append('  case 12: slot=-1;return raw;')
                continue
            score=code[:u.start()]+'return d;'
            vals.append('  case '+str(g)+': {\n'+score+'\n  }')
            switch.append('  case '+str(g)+': return project<'+u[1]+'>(raw,'+name+'Score<'+str(g)+'>(*this,ctx,raw,prob));')
        s+='template<unsigned g>\nE102_SEPARATE static int '+name+'Score(const State& state,unsigned ctx,unsigned raw,const BinProbModel_Std& prob){\n'+body+'  switch(g){\n'+'\n'.join(vals)+'\n  }\n  return 0;\n}\n'
        s+=head+'  switch(families[ctx]){\n'+'\n'.join(switch)+'\n  }\n  slot=-1;return raw;\n}\n'
    s+='#undef E102_SEPARATE\n} // namespace e102\n#endif\n'
    assert (W/cp).read_text()in (original,s)
    put(cp,s)
    p=R/'W2'
    for f in ['shape.csv','prefix.txt']:write(p/f,(R/'W1'/f).read_text())
    meta=json.loads((R/'W1/version.json').read_text())
    write(p/'version.json',json.dumps(dict(meta,tag='W2',equivalent='W1'),indent=1))
    sync()
def go():
    if not (R/'W2/decoded.csv').exists():
        specialize()
        if not (R/'versions/W2/identity.json').exists():
            with (R/'buildW2.log').open('wb')as f:subprocess.run(['make','-j'],cwd=W,env=dict(clean(),HHI_JOBS='5'),stdout=f,stderr=f,check=True)
            finish('W2')
        else:validate('W2',False,workers=3)
    for a,b in zip(rows(R/'W1/decoded.csv'),rows(R/'W2/decoded.csv')):
        assert all(a[c]==b[c]for c in ['case','input','samples','md5'])
    from timing102 import run,loadcheck
    while loadcheck() or float(P('/proc/loadavg').read_text().split()[0])>1.65:time.sleep(6)
    run('specialized',2,['Current','W1','W2','W2_0'])
if __name__=='__main__':go()
