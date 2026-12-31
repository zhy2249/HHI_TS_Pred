from fourteen import *
r15=root/'path15';lab15=r15/'lab';work15=r15/'work';tb15=r15/'tables';pub15=r15/'release'
def tab15(k):return read(tb15/(k+'.csv'))
def save15(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb15/(k+'.csv'),tmp.getvalue())
def build15(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab15/(k+'.cpp'),'-o',work15/k],check=True)
