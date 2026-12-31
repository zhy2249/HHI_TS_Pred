from sixteen import *
r17=root/'path17';lab17=r17/'lab';work17=r17/'work';tb17=r17/'tables';pub17=r17/'release'
def tab17(k):return read(tb17/(k+'.csv'))
def save17(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb17/(k+'.csv'),tmp.getvalue())
def build17(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab17/(k+'.cpp'),'-o',work17/k],check=True)
