from native import *
def patch(fun):
    def repl(s):
        t=fun(s).replace('"wire.h"','"fastwire.h"').replace('tq2::past.enter();','tq2::enter();')
        t=t.replace('    if(tq2::profile){\n      auto &a=tq2::a;', '    if(tq2::profile && tq2::profile!=0xd398){\n      auto &a=tq2::a;')
        return t
    return repl
if __name__=='__main__':relink('TQ2Fast',{'VLCReader':patch(header),'CABACReader':patch(reader),'BinDecoder':patch(entropy)})
