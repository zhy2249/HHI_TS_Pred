"""Optional common HHI initialization experiment. Independent of the prediction profile."""
import subprocess,shlex,json,sys,hashlib,os,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[2]
def patch(file,out):
    text=file.read_text()
    i=text.index('      for (i = 0;',text.index('      B[0][0] = 0;'))
    j=text.index('      /* De-blocking',i)
    new='''      if (fastMatrix)
      {
        // B[k][j] is zero outside the generated rectangle. Keep the k order
        // and round only at the two original stage boundaries.
        for (i = 0; i < DATA_BASE_SIZE; ++i)
        {
          for (k = 0; k <= scaleCutOffFh; ++k)
          {
            const int t = TT[i][k];
            for (j = 0; j <= scaleCutOffFv; ++j) IDCT[i][j] += t * B[k][j];
          }
          for (k = 0; k <= scaleCutOffFv; ++k)
          {
            const int u = (IDCT[i][k] + add1st) >> transformScale;
            for (j = 0; j < DATA_BASE_SIZE; ++j) Grain[i][j] += u * T[k][j];
          }
          for (j = 0; j < DATA_BASE_SIZE; ++j)
          {
            const int g = (Grain[i][j] + add1st) >> transformScale;
            m_grainSynt->dataBase[h][v][j][i] = CLIP3(-127, 127, g);
          }
        }
      }
      else
      {
'''
    text=text[:i]+new+'\n'.join('  '+k if k else '' for k in text[i:j].splitlines())+'\n      }\n\n'+text[j:]
    text=text.replace('#include <stdio.h>','#include <stdio.h>\n#include <cstdlib>')
    text=text.replace('  deriveFGSBlkSize();\n  dataBaseGen();','''  deriveFGSBlkSize();
  dataBaseGen();
#ifdef ATG82_COMPARE_FGS
  const auto n=sizeof(m_grainSynt->dataBase);
  if(fwrite(m_grainSynt->dataBase, 1, n, stdout)!=n) std::abort();
#endif''')
    text=text.replace('  uint32_t pseudoRandValEhv;','''  const char *v82=std::getenv("HHI_ATG_E82_FGS");
  CHECK(v82 && ((*v82!='0' && *v82!='1') || v82[1]), "Invalid HHI_ATG_E82_FGS");
  const bool fastMatrix=v82 && *v82=='1';
#ifndef ATG82_COMPARE_FGS
  fprintf(stdout,"ATG E8.2 shared film grain matrix=%d\\n",int(fastMatrix));
#endif
  uint32_t pseudoRandValEhv;''')
    out.write_text(text)
def gen(build,out):
    out.mkdir(exist_ok=True,parents=True)
    f=next(z for z in json.loads((build/'compile_commands.json').read_text()) if z['file'].endswith('/SEIFilmGrainSynthesizer.cpp') and '/CommonLib.dir/' in z['command'])
    origin=Path(f['file']);file=out/origin.name
    patch(origin,file)
    args=shlex.split(f['command']);args=args[:args.index('-o')]+['-I'+str(origin.parent)]
    obj=out/(file.name+'.o')
    subprocess.run(args+['-c',str(file),'-o',str(obj)],check=True)
    lib=out/'libCommonLib.a'
    shutil.copyfile(build/'lib'/lib.name,lib)
    subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
    work=build/'source/App/DecoderApp'
    argv=shlex.split((work/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    argv=[str(lib) if a.endswith('/libCommonLib.a') else a for a in argv]
    argv[argv.index('-o')+1]=str(out/'DecoderApp')
    subprocess.run(argv,cwd=work,check=True)
    check=out/'check.cpp'
    check.write_text('''#include "SEIFilmGrainSynthesizer.cpp"
#include <cstdlib>
int main(){
  int maxAbs=0;
  for(auto &row:g_trCoreDCT2P64[TRANSFORM_FORWARD])
    for(auto v:row)maxAbs=std::max(maxAbs,std::abs(int(v)));
  fprintf(stderr,"max coefficient %d\\n",maxAbs);
  if(maxAbs>128)return 1;
  for(unsigned h:{1080,2160,2304}){
    SEIFilmGrainSynthesizer g;
    g.create(h==1080?1920:3840,h,ChromaFormat::_420,10,1);
    g.fgsInit();
  }
}
''')
    exe=out/'check'
    subprocess.run(args+['-DATG82_COMPARE_FGS=1','-fsanitize=undefined','-fno-sanitize-recover=all',str(check),str(build/'lib/libCommonLib.a'),'-o',str(exe)],check=True)
    ref=None
    for v in ('0','1'):
        data=subprocess.check_output([str(exe)],env=dict(os.environ,HHI_ATG_E82_FGS=v))
        assert len(data)==3*13*13*64*64
        if ref is not None:assert ref==data
        ref=data
        print(v,len(data),hashlib.sha256(data).hexdigest())
if __name__=='__main__':gen(*map(lambda s:Path(s).resolve(),sys.argv[1:3]))
