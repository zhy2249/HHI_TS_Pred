from ten import *
r11=root/'path11';lab11=r11/'lab';work11=r11/'work';tb11=r11/'tables';pub11=r11/'release'
def tab11(k):return read(tb11/(k+'.csv'))
def save11(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb11/(k+'.csv'),tmp.getvalue())
def build11(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab11/(k+'.cpp'),'-o',work11/k],check=True)
