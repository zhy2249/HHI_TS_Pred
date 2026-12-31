from common102 import *
import shlex
here=R/'cmp';here.mkdir(exist_ok=True)
k='lowdelay_RaceHorsesC_s160_f3_q37'
def go():
    compile_cpp('probe_event')
    subprocess.run([R/'probe_event',R,k,'lean','2'],check=True)
    src=W/'source/Lib/CommonLib'
    program=(src/'E102Engine.cpp').read_text()
    program=program.replace('namespace e102 {','''#include <cstdio>
namespace e102 {
static int want[7];
static uint16_t expected[336];
static FILE *fs=nullptr;
static int stepN=0;
static bool seenDiff=false;
static void before(unsigned ctx,unsigned raw){
   if(!fs)fs=std::fopen("expected.bin","rb");
   if(std::fread(want,sizeof(want),1,fs)!=1 || std::fread(expected,sizeof(expected),1,fs)!=1)std::abort();
   if(ctx!=unsigned(want[0])||raw!=unsigned(want[1]))std::abort();
}
static void chk(unsigned j,unsigned v){
   if(v!=expected[j] && !seenDiff){fprintf(stderr,"field diff ord=%d frame=%d at=%d c=%d id=%u seen=%u need=%d\\n",stepN,want[4],want[5],want[0],j,v,expected[j]);}
}
static unsigned after(int d,unsigned q){
   if(d!=want[2]||q!=unsigned(want[3])){fprintf(stderr,"STOP step=%d event=%d c=%d raw=%d score=%d q=%d vs %d %d\\n",stepN,want[5],want[0],want[1],d,q,want[2],want[3]);std::exit(18);}
   ++stepN;return q;
}
''',1)
    program=program.replace('const Point a=point','before(ctx,raw);const Point a=point')
    program=re.sub(r'(const uint16_t q(\d+)=.*?;)\n',r'\1chk(\2,q\2);\n',program)
    program=re.sub(r'return (project<.+?>\(a.r,d\));',r'return after(d,\1);',program)
    write(here/'engine.cpp',program)
    b=W/'build/vscode-r';cwd=b/'source/App/DecoderApp'
    f=(b/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text()
    args=[a for v in f.splitlines()if v.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS ='))for a in shlex.split(v.split(' = ')[1])]
    subprocess.run(['g++',*args,'-I'+str(src),'-O1','-c',here/'engine.cpp','-o',here/'engine.o'],cwd=b,check=True)
    ln=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    ln[ln.index('-o')+1]=str(here/'check');ln.insert(ln.index('-o'),str(here/'engine.o'))
    subprocess.run(ln,cwd=cwd,check=True)
    with (here/'compare.log').open('wb')as f:
        u=subprocess.run([here/'check','-b',R/'Phase/streams/lean'/k/'stream.bin'],stdout=f,stderr=f,env=clean(),cwd=here)
    print(u.returncode,(here/'compare.log').read_text()[-600:])
go()
