from twelve import *
r13=root/'path13';lab13=r13/'lab';work13=r13/'work';tb13=r13/'tables';pub13=r13/'release'
def tab13(k):return read(tb13/(k+'.csv'))
def save13(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb13/(k+'.csv'),tmp.getvalue())
def build13(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab13/(k+'.cpp'),'-o',work13/k],check=True)
