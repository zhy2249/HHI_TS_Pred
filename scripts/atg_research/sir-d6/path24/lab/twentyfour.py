from twentythree import *
r24=root/'path24';lab24=r24/'lab';work24=r24/'work';tb24=r24/'tables';pub24=r24/'release'
def tab24(k):return read(tb24/(k+'.csv'))
def save24(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb24/(k+'.csv'),tmp.getvalue())
def build24(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab23),'-I'+str(lab22),'-I'+str(lab21),'-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab24/(k+'.cpp'),'-o',work24/k],check=True)
