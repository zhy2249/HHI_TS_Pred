from scores11 import *
def run(keys,tag='joint'):
 out=[]
 for off in keys:
  a=sum11(tag+str(off),['z','off','idx','power','span','route','correct'],'regular level ep total'.split())
  out+=a
  for f,x in by(a,lambda v:v['z']).items():
   z=x[0];print(z['off'],f,z['idx'],z['power'],z['span'],z['route'],z['correct'],*(str(round(r['total'],5))+'('+str(r['wins'])+')'for r in x))
 save11(tag+'_compare',out)
if __name__=='__main__':run(sys.argv[1:])
