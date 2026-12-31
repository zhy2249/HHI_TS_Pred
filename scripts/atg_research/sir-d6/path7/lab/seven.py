from six import *
base7=root/'path7';src7=base7/'lab';db=base7/'tables';w7=base7/'work';r7=base7/'release'
def tab7(k):return read(db/(k+'.csv'))
def save7(k,records):
 import io
 rows=list(records);f=io.StringIO();w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows);put(db/(k+'.csv'),f.getvalue())
def build7(name,flags=[]):
 subprocess.run(['g++','-I'+str(srcdir),*['-I'+str(root/('path'+str(i)+'/lab'))for i in (5,4,3,2)],'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,src7/(name+'.cpp'),'-o',w7/name],check=True)
