import pathlib,re
for p in sorted(pathlib.Path('.').glob('*.lean')):
 x=p.read_text().split('#print axioms')[0].rstrip()+'\n'
 ns=re.search(r'^namespace (\w+)',x,re.M)[1];t=re.findall(r'^theorem (\w+)',x,re.M)
 print(p,len(t))
 p.write_text(x+''.join('#print axioms '+ns+'.'+a+'\n' for a in t))
