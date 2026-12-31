from dev import *
from export import newtables,source
from observer import compile_src,link
def pilot(m,prefix):
 name='old'+str(m);repo=R/name
 wd=R/'probe'/name
 p=wd/prefix;p.mkdir(exist_ok=True)
 inl,changes,features=newtables(m,prefix,source)
 put(p/'E10Models.inl',inl)
 put(p/'Contexts.cpp',(repo/'source/Lib/CommonLib/Contexts.cpp').read_text())
 compile_src(repo,p/'Contexts.cpp','CommonLib',p/'Contexts.o')
 exe=wd/('eval'+prefix)
 link(repo,'DecoderApp',[wd/'BinDecoder.o',wd/'VLCReader.o',wd/'ContextModelling.o',p/'Contexts.o'],exe)
 for k,z in cases.items():
    if z['role']!='dev':continue
    trans(name,'eval'+prefix,k,z)
 print('done',m,prefix,len(changes),features,flush=True)
if __name__=='__main__':
 for x in sys.argv[1:]:
    m=int(next(s for s in x if s.isdigit()))
    pilot(m,x)
