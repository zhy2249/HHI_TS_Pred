from out34 import *
def example(save=False,raw=False):
 if raw:
  with (root.parent/'sir-d5/bvi/030/sample.rich').open('rb')as f,(root/'work/bvi/030/fields.bin').open('rb')as g:
   f.seek(42*115);e=f.read(42);g.seek(24*115);s=list(g.read(24)[4:20]);assert (e[9],e[8])==(13,1)
   assert s==[4,16,2,5,3,11,9,1,3,0,75,23,1,0,2,2]
 x,y,u,v,step,dq,n,k,m,o=2,5,3,11,9,1,3,1,2,2
 results=[]
 for card in read34('cards'):
  mode=int(card['mode']);label=card['label']
  a=(wk34/(card['key']+'.bin')).read_bytes();b=(wk34/(label+'.bin')).read_bytes()
  assert len(b)==12406 and len(a)==12570 and a[:10522]==b[:10522]
  lut=b[10522:10586]
  def remap(i):
   return i if i<240 else 240 if i<256 else i+71 if i<384 else 240+lut[i-384] if i<448 else i-185
  for i in range(512):
   q=remap(i)
   assert a[10522+4*i:10526+4*i]==b[10586+4*q:10590+4*q]
  pair=min(max(0,3+x-u),7)*8+min(max(0,3+y-v),7)
  ids=[64+4*(step-1)+dq,192+8*o+min(7,m-o),320+(pair if mode==2 else 2*min(31,x+y)+(k!=0)),448+(pair if mode==5 else 16*min(3,max(0,x+y-1)//2)+4*min(3,n)+min(k,3)if mode==2 else 4*n+min(k,3))]
  for lane in range(8):
   def value(i):return ((b[10586+4*remap(i)+(lane%4)]>>(4*(lane//4)))&15)-8
   z=[value(i)for i in ids]
   results.append(dict(label=label,stream=30,event=115,lane=lane,**{f'old{i}':t for i,t in enumerate(ids)},**{f'packed{i}':remap(t)for i,t in enumerate(ids)},**{f'w{i}':t for i,t in enumerate(z)},F=64*sum(z)))
 send34('example',results,save)
if __name__=='__main__':example(True,True)
