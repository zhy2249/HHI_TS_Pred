from play import *
def calculate():
 # Legacy reference rows in the fast replay are fetched from the recorded C path.
 # Replace the zero cost of reading a recorded row by the actual inherited model loads.
 ledger=idx(prev('points'),'case','name')
 counts=['s','q','h','b']
 a=get('points')
 for r in a:
  z=cat[r['case'],];bank=tab[r['name'],]['banks'].split()
  for t,b in enumerate(bank):
   if b in ('R0','R1'):
    n=int(z[roles[t]]);cost=30 if t==0 else 26
    exp=cost*n
    assert int(ledger[r['case'],'R-ALL'][counts[t]])==exp
    assert int(r[counts[t]])in (0,exp)
    r[counts[t]]=exp
    if n:r['peak']=max(int(r['peak']),cost)
  if r['matched']:
   other=ledger[r['case'],r['matched']]
   assert all(int(other[k])==int(r[k])for k in counts+['bits','peak']),r['name']
 write(tables/'points.csv',a)
 total=sum(1 for r in a if r['matched'])
 print('legacy cost agreement',total)
if __name__=='__main__':calculate()
