from seventeen import *
r18=root/'path18';lab18=r18/'lab';work18=r18/'work';tb18=r18/'tables';pub18=r18/'release'
def tab18(k):return read(tb18/(k+'.csv'))
def save18(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb18/(k+'.csv'),tmp.getvalue())
def build18(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab18/(k+'.cpp'),'-o',work18/k],check=True)
