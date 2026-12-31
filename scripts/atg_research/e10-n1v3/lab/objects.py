from core import *
b=proj/'build/vscode-r'
for lib in ('EncoderLib','CommonLib','DecoderLib','CommonAnalyserLib','DecoderAnalyserLib','Utilities'):
 file=b/'source/Lib'/lib/'CMakeFiles'/(lib+'.dir')/'build.make'
 if not file.is_file():continue
 obj=[i for i in re.findall(r'^([a-zA-Z][^\n:]+?\.cpp\.o): [^\n]+flags\.make$',file.read_text(),re.M)if not i.endswith('ContextModelling.cpp.o')]
 if not obj:continue
 log(lib,len(obj))
 subprocess.run(['make','-j2','-f',file,*obj],cwd=b,check=True)
put(meta/'objects.json',{'ready':True})
