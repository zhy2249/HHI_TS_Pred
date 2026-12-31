from twentynine import *
import math,numpy as np
width=[1,20,37,160,1362]
def length(K,n):return 2*(n.bit_length()-1)+1+(math.comb(K,n)-1).bit_length()if n else 0
def run():
 x=np.zeros((5,1363),'<i4')
 for k,w in enumerate(width):
  for n in range(1,w+1):x[k,n]=length(w,n)
 with (work29/'lengths.i32').open('wb')as f:f.write(x.tobytes());f.flush();os.fsync(f.fileno())
if __name__=='__main__':run()
