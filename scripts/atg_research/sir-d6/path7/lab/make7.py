from seven import *
def gen():
 z=(srcdir/'trim.hpp').read_text()
 z=z[z.index('struct FoldBody'):z.index('struct DriftBody')]
 z=z.replace('struct FoldBody','#include "engine7.hpp"\nnamespace edge7 {\nstruct Body').replace('query(const Event&e,const Side&s)','query(const Event&e,const Side&s,int advance)').replace('last.step+hist.shift','last.step+hist.shift+advance')
 put(src7/'body7.hpp','#pragma once\n'+z+'}\n')
if __name__=='__main__':gen()
