from thirteen import *
r14=root/'path14';lab14=r14/'lab';work14=r14/'work';tb14=r14/'tables';pub14=r14/'release'
def tab14(k):return read(tb14/(k+'.csv'))
def save14(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb14/(k+'.csv'),tmp.getvalue())
def build14(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab14/(k+'.cpp'),'-o',work14/k],check=True)
