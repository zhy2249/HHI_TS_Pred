from twentyeight import *
r29=root/'path29';lab29=r29/'lab';work29=r29/'work';tb29=r29/'tables';pub29=r29/'release'
def tab29(k):return read(tb29/(k+'.csv'))
def save29(k,rows):
 import io
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 put(tb29/(k+'.csv'),tmp.getvalue())
def build29(k,flags=[]):
 subprocess.run(['g++','-I'+str(lab28),'-I'+str(lab27),'-I'+str(lab26),'-I'+str(lab25),'-I'+str(lab24),'-I'+str(lab23),'-I'+str(lab22),'-I'+str(lab21),'-I'+str(lab20),'-I'+str(lab19),'-I'+str(lab18),'-I'+str(lab17),'-I'+str(lab16),'-I'+str(lab15),'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(lab8),'-I'+str(src7),'-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,lab29/(k+'.cpp'),'-o',work29/k],check=True)
