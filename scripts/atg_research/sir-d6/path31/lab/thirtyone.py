from thirty import *
r31=root/'path31';lab31=r31/'lab';work31=r31/'work';tb31=r31/'tables';pub31=r31/'release'
def tab31(k):return read(tb31/(k+'.csv'))
def save31(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb31/(k+'.csv'),tmp.getvalue())
def build31(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab30),'-I'+str(lab29),'-I'+str(lab28),'-I'+str(lab27),'-I'+str(lab26),'-I'+str(lab25),'-I'+str(lab24),'-I'+str(lab23),'-I'+str(lab22),'-I'+str(lab21),'-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab31/(k+'.cpp'),'-o',work31/k],check=True)
