from eight import *
r9=root/'path9';lab9=r9/'lab';work9=r9/'work';tb9=r9/'tables';pub9=r9/'release'
def tab9(k):return read(tb9/(k+'.csv'))
def save9(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb9/(k+'.csv'),tmp.getvalue())
def build9(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab9/(k+'.cpp'),'-o',work9/k],check=True)
