from out35 import *
from struct import unpack
def bound35(save=False):
 rows=[]
 for n,f in [('Pool35',root/'path34/work/R2p0.bin'),('Line35',wk35/'P16e1.bin')]:
  b=f.read_bytes();d=list(unpack('12570b',b))
  slopes=d[9634:10226]
  def mx(r,i):
   return [abs(d[1362+i*48+j])+abs(slopes[16*r+j])+3*abs(slopes[16*r+8+j])for j in range(8)]
  first=max(sum(mx(13,i))for i in range(160))
  amp=(192*64+1792*first+8*192*128+32)//64
  peak=max(max(mx(r,i))for i in range(160)for r in range(37))
  assert amp<=32767 and peak<500
  maxprod=8*64*peak*1792+8*192*(128*64+8192)
  assert maxprod<2**31
  rows.append(dict(label=n,direction=peak,firstSum=first,integerBound=amp,dotBound=maxprod,errorBound=1023*7,termBound=3072,stepBound=3072*7))
 send35('limits',rows,save)
 if save:print(rows)
if __name__=='__main__':bound35(True)
