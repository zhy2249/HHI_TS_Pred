from scores11 import *
def test(tag='trial',s=True):
 ref={x['i']:x for x in tab10('verified_select')if x['label']=='Scale8'}
 src=tab11(tag)
 for r in src:
  u=ref[r['i']];assert abs(100*(float(u['cost'])-float(r['cost']))/int(co[r['i']]['bits'])-float(r['total']))<1e-7
  if r['tiny']=='0'and r['code'][1]=='0':assert r['inner']==u['digest']
  assert abs(float(r['total'])-sum(float(r[j])for j in ['regular','level','ep']))<1e-7
 vals=sum11(tag,'code tiny shift object engine table'.split(),'regular level ep total'.split(),write=s)
 if s:
  for k,x in by(vals,lambda r:(r['code'],r['tiny'],r['shift'])).items():print(*k,x[0]['engine'],*[f"{v['total']:.5f}({v['wins']})" for v in x])
 return vals
if __name__=='__main__':test(sys.argv[1]if len(sys.argv)>1 else 'trial')

