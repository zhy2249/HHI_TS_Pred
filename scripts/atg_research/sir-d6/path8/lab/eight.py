from seven import *
home=root/'path8';lab8=home/'lab';work8=home/'work';tb8=home/'tables';pub8=home/'release';L5=root/'path5/lab'
def tab8(k):return read(tb8/(k+'.csv'))
def save8(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb8/(k+'.csv'),tmp.getvalue())
def build8(k,flags=[]):
 subprocess.run(['g++','-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab8/(k+'.cpp'),'-o',work8/k],check=True)
