from twentyone import *
r22=root/'path22';lab22=r22/'lab';work22=r22/'work';tb22=r22/'tables';pub22=r22/'release'
def tab22(k):return read(tb22/(k+'.csv'))
def save22(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb22/(k+'.csv'),tmp.getvalue())
def build22(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab21),'-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab22/(k+'.cpp'),'-o',work22/k],check=True)
