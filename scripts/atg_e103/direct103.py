"""C1. Compute an address before the effective probability and remove the latest-outcome inputs."""
from build103 import *
instant={16,19,33,196,197,200,201,230,234,235,301,304,305,308,328,333,*range(260,280),*range(315,321)}
carrier={1,34,100,101,104,106,107,108,109,110,111,196,198,199,204,206,207,228,229,304,305}
def close(code):
    h=stateflow()
    # Save the last identifier, but never its probability and true label in these per-family slots.
    h=h.replace('  uint32_t item[20]{};','  uint16_t ids[20]{};\n  uint8_t stamp[20]{};')
    h=h.replace('  uint32_t pulse=0;\n','').replace('  unsigned saved(unsigned i)const{return item[i]>>19;}\n','')
    h=h.replace('(item[i]>>8)&2047u','ids[i]').replace('item[i]?uint8_t(t-item[i])','ids[i]?uint8_t(t-stamp[i])')
    begin=h.index('    if(j<20&&item');end=h.index('    chain=',begin)
    h=h[:begin]+'''    if(j<20 && uint8_t(k-stamp[j])>=192)stamp[j]=uint8_t(k-192);
    stamp[g]=uint8_t(k);
    ids[g]=uint16_t(1+c);
'''+h[end:]
    h=re.sub(r'    pulse=.+\n','',h).replace('see(unsigned c,unsigned r,unsigned y','see(unsigned c,unsigned,unsigned y')
    assert 'saved('not in code and 'pulse'not in code and 'item['not in h
    return h
def strict(t,p,m):
    if (R/t/'decoded.csv').is_file():return
    route,sig,banks=getinput(p,m)
    fields={k for bank in banks for a,s,key,vec in bank for k,v in key}
    assert not fields.intersection(instant|carrier)
    codeB(t,p,m)
    path=common/'E103Engine.cpp'
    src=(W/path).read_text()
    put(dest/'State.h',close(src))
    obs=dest/'Observation.h'
    body=rename((frozen2/common/'E102/Observation.h').read_text()).replace('auto v=m.getStateUsed(),u=m.getState();','auto u=m.getState();').replace('z.fast=v.first;z.slow=v.second;','')
    assert 'getStateUsed()'not in body
    put(obs,body)
    spec=R/t/'version.json'
    write(spec,json.dumps(dict(json.loads(spec.read_text()),design='C',direct=len(fields)),indent=1));sync()
    build(t)
if __name__=='__main__':
    strict('C1','Strict','s5')
    strict('C2','Strict','s7')
