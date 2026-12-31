import shutil
from robust10 import *
def gen_sc():
 s=(lab10/'robust10.hpp').read_text()
 s=patch(s,'t.z[j]=t.z[j]*(v>=baseGate?.999998f:.99993f)', 't.z[j]=t.z[j]*(1.f-(v>=baseGate?.000002f:.00007f)*lr/.0028f)')
 s=patch(s,'auto p="path10/work/"+tag','auto p="path10/work/scaled/"+tag')
 put(lab10/'decay10.hpp',s)
 s=(lab10/'resume10.cpp').read_text()
 s=s.replace('robust10.hpp','decay10.hpp').replace('path10/work/opt','path10/work/scaled/opt').replace('path10/tables/Ctrain','path10/tables/Strain').replace('open("path10/work",','open("path10/work/scaled",')
 put(lab10/'slow10.cpp',s)
 for name in ['cast10','compare10']:
  s=(lab10/(name+'.cpp')).read_text().replace('path10/work/C16_', 'path10/work/scaled/C16_').replace('?"path9":"path10"','?"path9":"path10"').replace('+"/work/"+q+".int"','+"/work/"+(k<0?"":"scaled/")+q+".int"').replace('tables/charge_','tables/scaled_')
  put(lab10/(name+'s.cpp'),s)
 (work10/'scaled').mkdir(exist_ok=True)
 f='opt16_0_6.state';shutil.copyfile(work10/f,work10/'scaled'/f)
if __name__=='__main__':gen_sc()

