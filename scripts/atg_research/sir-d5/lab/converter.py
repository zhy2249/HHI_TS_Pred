from observer import *
k=(lab/'atoms.cpp').read_text()
l=(lab/'enrich.cpp').read_text()
src=(lab/'convert.src').read_text().replace('@PREFIX@',k[k.index('t.earlier='):k.index('t.seq=seq;')+10]).replace('@RICH@',l[l.index('if(t.role!=last)'):l.index('save(t);regular')])
write(comp/'convert.cpp',src)
subprocess.run(['g++','-O3','-std=c++17','-I'+str(lab),comp/'convert.cpp','-o',comp/'convert'],check=True)
