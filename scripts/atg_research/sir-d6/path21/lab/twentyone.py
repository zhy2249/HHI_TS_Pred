from twenty import *
r21=root/'path21';lab21=r21/'lab';work21=r21/'work';tb21=r21/'tables';pub21=r21/'release'
def tab21(k):return read(tb21/(k+'.csv'))
def save21(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb21/(k+'.csv'),tmp.getvalue())
def build21(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab21/(k+'.cpp'),'-o',work21/k],check=True)
