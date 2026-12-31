from scores11 import *
def run(keys):
 all0=[]
 for k in keys:
  a=sum11('digital'+k,'off z id power block map'.split(),['regular','level','ep','total'])
  for v in a:all0.append(v)
  print('off',k)
  for b,r in by(a,lambda x:x['z']).items():
   v=r[0];print(b,v['id'],v['block'],v['map'],v['power'],*(round(u['total'],5)for u in r))
 save11('digital',all0)
if __name__=='__main__':run(sys.argv[1:])

