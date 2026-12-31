from five import *
def compare():
 seq=[]
 for tag in ['vint','hint']:
  typ='V'if tag=='vint'else'H'
  for q in take(tag+'_select_roll'):
   seq.append(dict(family=typ,**q))
 export('selection',seq)
 for k,v in by(seq,lambda z:(z['family'],z['mode'],z['width'])).items():
  if k[0]=='V':continue
  print(k[1],k[2],'/'.join(f"{x['cfg']} {float(x['extra']):.5f} {x['wins']}"for x in v))
if __name__=='__main__':compare()
