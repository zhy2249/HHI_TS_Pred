from deploy101 import *
def inject():
    active=R/'versions/C1/HHI'
    header=T1/'State.h'
    s=(active/header).read_text()
    s=s.replace('#include "Mode.h"','#include "Mode.h"\n#include "CommonLib/Contexts.h"')
    s=s.replace('  unsigned predict(const Point&);','  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);')
    i=s.index('  template<class Prob>');s=s[:i]+s[s.index('  void advance(',i):]
    changes={header:s}
    obs=(active/T1/'Observation.h').read_text().replace('ctx,const Prob&m){','ctx,const Prob&m,unsigned raw){').replace('z.r=m.state_est();','z.r=uint16_t(raw);')
    changes[T1/'Observation.h']=obs
    for kind in ['Encoder','Decoder']:
        rel=P('source/Lib')/(kind+'Lib')/('Bin'+kind+'.cpp')
        changes[rel]=(active/rel).read_text().replace('path.request(ctxId,probModel)','path.request(ctxId,raw,probModel)')
    for f,v in changes.items():
        if (W/f).read_text()==v:continue
        assert sha(W/f)==sha(active/f),f
        write(W/f,v)
def inline(tag,group,choice):
    p=R/group
    spec=json.loads((p/'spec.json').read_text());idx=spec['methods'].index(choice)
    assert spec['active'][idx]==5
    for name,h in json.loads((p/'weights.json').read_text()).items():assert sha(p/name)==h
    emit(tag,spec['ids'][idx],p/choice)
    file=W/common/'E101Engine.cpp';s=file.read_text()
    s=s.replace('unsigned State::predict(const Point&a) {','''unsigned State::request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob) {
  if(prev!=this->a.node){sample(region,*this);prev=this->a.node;}
  const Point a=point(*this,ctx,prob,raw);''')
    write(file,s)
    sync()
if __name__=='__main__':
    inject();inline(*sys.argv[1:])
