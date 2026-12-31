from fifteen import *
r16=root/'path16';lab16=r16/'lab';work16=r16/'work';tb16=r16/'tables';pub16=r16/'release'
def tab16(k):return read(tb16/(k+'.csv'))
def save16(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb16/(k+'.csv'),tmp.getvalue())
def build16(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab16/(k+'.cpp'),'-o',work16/k],check=True)
