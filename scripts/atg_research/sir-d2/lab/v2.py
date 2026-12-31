from share import *
def do(names):
 new=[]
 for name in names:
  for fmt,style in [('26','weak'),('28','weak'),('28','strong'),('28','raw'),('15','weak'),('17','weak'),('38','weak')]:
   nm='x'+name[1:]
   if not (models/(nm+'.coeff')).exists():shutil.copyfile(models/(name+'.coeff'),models/(nm+'.coeff'))
   emit2(nm,fmt,style)
   new.append(nm+'_'+fmt+('_'+style if style!='weak'else''))
 write(work/'x.list',' '.join(new)+'\n')
if __name__=='__main__':do(sys.argv[1:])
