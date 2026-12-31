from nine import *
r10=root/'path10';lab10=r10/'lab';work10=r10/'work';tb10=r10/'tables';pub10=r10/'release'
def tab10(k):return read(tb10/(k+'.csv'))
def save10(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb10/(k+'.csv'),tmp.getvalue())
def build10(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab10/(k+'.cpp'),'-o',work10/k],check=True)
