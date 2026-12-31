from registry import *
def build(i,full=False):
 dst=bin0/str(i);f=dst/'E10Models.inl'
 z=entry(i);assert f.read_text()==compile_source(i,z)
 s=replace((cm/'Contexts.cpp').read_text(),'#include "E10Models.inl"','#include "'+str(f)+'"')
 stamp=dst/'complete.json'
 if stamp.is_file():
  q=rd(stamp);assert sha(f)==q['source'] and sha(dst/'DecoderApp')==q['decoder']
  if not full or (dst/'EncoderApp').exists():return
 t=dst/'Contexts.cpp';put(t,s)
 o=dst/'Contexts.o'
 run(['g++',*flags(),'-I'+str(cm),'-c',t,'-o',o],dst,'compile')
 for exe in (['DecoderApp','EncoderApp']if full else ['DecoderApp']):bind(exe,[o],dst/exe)
 put(stamp,dict(source=sha(f),decoder=sha(dst/'DecoderApp'),object=sha(o),encoder=sha(dst/'EncoderApp') if full else ''))
 log('compile',i)
if __name__=='__main__':
 keys=list(map(int,sys.argv[1:]))or list(range(1,31))
 with cf.ThreadPoolExecutor(4)as pool:list(pool.map(build,keys))

