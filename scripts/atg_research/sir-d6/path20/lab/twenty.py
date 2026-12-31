from nineteen import *
r20=root/'path20';lab20=r20/'lab';work20=r20/'work';tb20=r20/'tables';pub20=r20/'release'
def tab20(k):return read(tb20/(k+'.csv'))
def save20(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb20/(k+'.csv'),tmp.getvalue())
def build20(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab20/(k+'.cpp'),'-o',work20/k],check=True)
