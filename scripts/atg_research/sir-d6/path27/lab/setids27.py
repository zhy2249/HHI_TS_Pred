from twentyseven import *
import shlex
def run():
 h=p/'e10-q2/HHI';src=h/'source/Lib'
 a=(src/'CommonLib/ContextModelling.h').read_text()
 assert re.search(r'0 /\*unused\*/,\s*1,\s*2,\s*0,\s*3,\s*3,\s*3,\s*3',a)
 b=(src/'DecoderLib/CABACReader.cpp').read_text()
 assert 'for (int k = 1; k <= GTN && gtX; k++)'in b
 cfg=h/'build/vscode-r/source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make'
 args=sum([shlex.split(v.split(' = ')[1])for v in cfg.read_text().splitlines()if v.startswith('CXX_')],[])
 subprocess.run(['g++',*args,lab27/'sets27.cpp',work21/'Split21/Ctx.o','-Wl,--start-group',*(h/'lib/release'/a for a in ('libCommonLib.a','libDecoderLib.a','libUtilities.a')),'-Wl,--end-group','-o',work27/'sets27'],check=True)
 output=subprocess.check_output([work27/'sets27'],text=True);put(tb27/'ctxt.csv',output)
 print(output)
if __name__=='__main__':run()
