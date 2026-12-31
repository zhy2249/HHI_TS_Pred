from fourteen import *
from collections import Counter
import struct
def compress():
 src=work10/'V8.dat'
 assert sha(src)==json.loads((pub13/'frozen.json').read_text())['files'][str(src.relative_to(root))]
 b=src.read_bytes();assert len(b)==94952
 a=[b[1528+16*i:1544+16*i]for i in range(3056)]
 ex=[(b[i//2]>>(4*(i%2)))&15 for i in range(3056)]
 z=[b[50440+16*i:50456+16*i]for i in range(2182)]
 summary=[]
 def rank(name,rows):
  pattern,n=Counter(rows).most_common(1)[0];output=[pattern];look=[0]*len(rows);selectors=[];masks=[];begins=[]
  for i in range(0,len(rows),64):
   mask=0;beg=len(output)
   for j,v in enumerate(rows[i:i+64]):
    if v!=pattern:
     mask|=1<<j;look[i+j]=len(output);output.append(v)
   masks.append(mask);begins.append(beg)
  for t,u in enumerate(rows):
   s=t//64;j=t%64
   dest=0 if not(masks[s]>>j&1) else begins[s]+(masks[s]&((1<<j)-1)).bit_count()
   assert output[dest]==u and dest==look[t]
  summary.append(dict(name=name,rows=len(rows),shared=n,compressed=len(output),mask=len(masks)*10,raw_cost=len(rows)*16,ranks=len(output)*16+len(masks)*10,word_index=len(output)*16+len(rows)*2))
  return b''.join(output),struct.pack('<'+'Q'*len(masks)+'H'*len(masks),*(masks+begins)),struct.pack('<'+'H'*len(look),*look)
 aa,u,m=rank('input_and_read',a);zz,v,n=rank('write',z)
 assert len(aa)==2259*16 and len(zz)==1797*16
 # retain all original exponents. Access is parallel to address computation.
 for j,x in enumerate((u+v,m+n),1):
  dest=work14/f'exact{j}.dat'
  data=x+b[:1528]+aa+b[50424:50440]+zz+b[85352:]
  with dest.open('wb')as f:f.write(data);f.flush();os.fsync(f.fileno())
  print(dest.name,len(data),sha(dest))
 save14('folding',summary)
if __name__=='__main__':compress()
