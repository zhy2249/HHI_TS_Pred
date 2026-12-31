from eighteen import *
r19=root/'path19';lab19=r19/'lab';work19=r19/'work';tb19=r19/'tables';pub19=r19/'release'
def tab19(k):return read(tb19/(k+'.csv'))
def save19(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb19/(k+'.csv'),tmp.getvalue())
def build19(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab19/(k+'.cpp'),'-o',work19/k],check=True)
