"""Optional in-place coding of a full CABAC update. Only the active arithmetic path calls updateEncoded."""
from common102 import *
from deploy102 import dest,common,put,emit
from batch102 import finish
K0=R/'versions/K0/HHI'
def activate():
    src=K0/common/'Contexts.h'
    h=src.read_text()
    s=h
    assert s.count('  void updateShortWin(unsigned bin)')==1
    i=s.index('  void updateShortWin(unsigned bin)')
    s=s[:i]+'''#if JVET_BJUT_ATG_E102
  // The high bit marks the projected representation. Inactive and externally
  // restored contexts retain both original diagnostic values.
  void updateEncoded(unsigned bin)
  {
    const unsigned flip = 32767u * bin;
    const unsigned mask0=(1u << (m_rate >> 4))-1;
    const unsigned mask1=(1u << (m_rate & 15))-1;
    const unsigned h0=(((m_state[0]^flip)&mask0)==mask0);
    const unsigned h1=(((m_state[1]^flip)&mask1)==mask1);
    // An ordinary full update only consumes the two nominal poles.
    update(bin);
    const unsigned r=state_est();
    m_stateUsed[0]=uint16_t(0x8000u | r | (bin<<9) | (h0<<10) | (h1<<11));
    m_stateUsed[1]=0;
  }
private:
  unsigned restorePole(unsigned i) const
  {
    const unsigned tag=m_stateUsed[0], bit=(tag>>9)&1, mask=32767u*bit;
    const unsigned z=m_state[i]^mask;
    const unsigned k=i?(m_rate&15):(m_rate>>4);
    const unsigned correction=(tag>>(10+i))&1;
    const unsigned x=z+(z-correction)/((1u<<k)-1);
    const int offset=i?(m_rateOffset[bit]&15):(m_rateOffset[bit]>>4);
    const unsigned e=unsigned(std::max(2,int(k)+offset-ADJUSTMENT_RANGE));
    return (x-(x>>e))^mask;
  }
  void exposeUsed()
  {
    if(m_stateUsed[0]&0x8000u){
      const unsigned a=restorePole(0),b=restorePole(1);
      m_stateUsed[0]=uint16_t(a);m_stateUsed[1]=uint16_t(b);
    }
  }
public:
#endif
'''+s[i:]
    for head in ['  void updateShortWin(unsigned bin)','  void setLog2WindowSize(uint8_t log2WindowSize)']:
        key=head+'\n  {\n'
        assert s.count(key)==1
        s=s.replace(key,key+'#if JVET_BJUT_ATG_E102\n    exposeUsed();\n#endif\n')
    for token in ['m_weight = weight;', 'm_rate = rate;', 'm_rateOffset[bin] = rateOffset;']:
        assert s.count('{ '+token+' }')==1,token
        s=s.replace('{ '+token+' }','{\n#if JVET_BJUT_ATG_E102\n    exposeUsed();\n#endif\n    '+token+'\n  }')
    key='  uint16_t state_est() const\n  {\n'
    assert key in s
    s=s.replace(key,key+'#if JVET_BJUT_ATG_E102\n    if(m_stateUsed[0]&0x8000u)return uint16_t(m_stateUsed[0]&511u);\n#endif\n')
    begin=s.index('  uint16_t state() const\n  {');end=s.index('  uint8_t mps() const',begin)
    side=s[begin:end].replace('m_stateUsed[0]','views.first').replace('m_stateUsed[1]','views.second').replace('  {\n','  {\n    const auto views=getStateUsed();\n',1)
    s=s[:begin]+side+s[end:]
    k='  std::pair<uint16_t, uint16_t> getStateUsed() const { return {m_stateUsed[0], m_stateUsed[1]}; }'
    assert s.count(k)==1
    s=s.replace(k,'''  std::pair<uint16_t, uint16_t> getStateUsed() const
  {
#if JVET_BJUT_ATG_E102
    if(m_stateUsed[0]&0x8000u)return {uint16_t(restorePole(0)),uint16_t(restorePole(1))};
#endif
    return {m_stateUsed[0],m_stateUsed[1]};
  }''')
    put(common/'Contexts.h',s)
    for who in ['Encoder','Decoder']:
        f=P('source/Lib')/(who+'Lib')/('Bin'+who+'.cpp')
        h=(K0/f).read_text()
        key='  probModel.update(bin);';assert h.count(key)==1
        put(f,h.replace(key,'''#if JVET_BJUT_ATG_E102
  if(path.mode)probModel.updateEncoded(bin);
  else
#endif
  probModel.update(bin);'''))
    # No hidden retrieval of projected poles for the hot addressing path.
    h=(K0/dest/'Observation.h').read_text().replace('auto v=m.getStateUsed(),u=m.getState();','auto u=m.getState();').replace('z.fast=v.first;z.slow=v.second;','')
    assert 'getStateUsed' not in h
    put(dest/'Observation.h',h)
    sync()
def run(tag,register):
    if (R/tag/'decoded.csv').exists():return
    assert (R/'P4/decoded.csv').exists()
    emit(tag,'Basis','parallel',True)
    text=(W/common/'E102Engine.cpp').read_text()
    assert not any(t in text for t in ['a.slow','a.fast','q1=','q34=','q110=','q111='])
    if register:activate()
    with (R/('build'+tag+'.log')).open('wb')as f:
        subprocess.run(['make','-j'],cwd=W,stdout=f,stderr=f,check=True,env=dict(clean(),HHI_JOBS='5'))
    finish(tag)
if __name__=='__main__':
    run('K0',False);run('K1',True)

