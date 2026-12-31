from thirtyfour import *
r35=root/'path35';lab35=r35/'lab';work35=r35/'work';tb35=r35/'tables';pub35=r35/'release'
def tab35(k):return read(tb35/(k+'.csv'))
def save35(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb35/(k+'.csv'),tmp.getvalue())
def build35(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab34),'-I'+str(lab33),'-I'+str(lab32),'-I'+str(lab31),'-I'+str(lab30),'-I'+str(lab29),'-I'+str(lab28),'-I'+str(lab27),'-I'+str(lab26),'-I'+str(lab25),'-I'+str(lab24),'-I'+str(lab23),'-I'+str(lab22),'-I'+str(lab21),'-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab35/(k+'.cpp'),'-o',work35/k],check=True)
