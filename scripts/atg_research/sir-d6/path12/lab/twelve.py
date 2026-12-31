from eleven import *
r12=root/'path12';lab12=r12/'lab';work12=r12/'work';tb12=r12/'tables';pub12=r12/'release'
def tab12(k):return read(tb12/(k+'.csv'))
def save12(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb12/(k+'.csv'),tmp.getvalue())
def build12(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab12/(k+'.cpp'),'-o',work12/k],check=True)
