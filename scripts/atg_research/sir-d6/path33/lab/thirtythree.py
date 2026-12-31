from thirtytwo import *
r33=root/'path33';lab33=r33/'lab';work33=r33/'work';tb33=r33/'tables';pub33=r33/'release'
def tab33(k):return read(tb33/(k+'.csv'))
def save33(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb33/(k+'.csv'),tmp.getvalue())
def build33(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab32),'-I'+str(lab31),'-I'+str(lab30),'-I'+str(lab29),'-I'+str(lab28),'-I'+str(lab27),'-I'+str(lab26),'-I'+str(lab25),'-I'+str(lab24),'-I'+str(lab23),'-I'+str(lab22),'-I'+str(lab21),'-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab33/(k+'.cpp'),'-o',work33/k],check=True)
