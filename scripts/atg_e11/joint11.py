from quant11 import *
def make(tag='Q2'):
    old=R/'versions/Q1/HHI'
    def read(f):return (old/f).read_text()
    put(common/'E11Mode.h',read(common/'E11Mode.h').replace('"Q1"','"'+tag+'"'))
    put(common/'E11Frontier.h',read(common/'E11Frontier.h').replace('int64_t limit=4ll<<15;', 'int64_t limit=2ll<<15;'))
    put(lib/'EncoderLib/E11Decision.h',(T/'joint11.h').read_text())
    for kind in ('Intra','Inter'):
        path=lib/f'EncoderLib/{kind}Search.cpp'
        s=read(path);line=next(t for t in s.splitlines()if 'E11::settle('in t)
        extra='CPelBuf(ptList.res,area),qp'if kind=='Intra'else 'csFull->getOrgResiBuf(compArea),cQP'
        put(path,s.replace(line,line[:-2]+','+extra+');'))
    sync();build(tag)
if __name__=='__main__':make()
