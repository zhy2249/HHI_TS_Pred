from pack import *
def make():
 out=[]
 for fold in [0,1,2,3,9]:
  terms=coeff(fold,'G4')
  d=bytearray(b'P4A1')+bytes(map(family,range(37)))
  for i,arr in enumerate(terms):
   assert len(arr)==4
   for j,k in arr:
    assert 45<=j<=190
    d+=bytes([j,k])
    if fold==9:out.append(dict(receiver=targets[i]['key'],source_id=j,mode=geom(j,i)[0][0],owner=geom(j,i)[0][2],exp=geom(j,i)[0][1],sign=1 if k<16 else -1,shift=k%16))
  assert len(d)==337
  (rootpkg/f'P4_{fold}.p4').write_bytes(d)
 save('compact',out)
if __name__=='__main__':make()
