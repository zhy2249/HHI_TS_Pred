from thirty import *
import early30
def match(k,save=True):
 v=early30.evaluate(k,save)
 out=[]
 for (name,scale),rows in by(v,lambda r:(r['label'],r['scale'])).items():
  u=rows[0];mask=int(u['mask']);arm=int(u['version'])
  levels=64*(mask.bit_count()+(mask&15).bit_count());n=0 if name=='Start'else int(name[name.index('r')+1:name.index('m')])
  gate=(0 if name=='Start'else 160*8 if arm==0 else 37*8 if arm==2 else 0)
  extra=8*37*n.bit_count()
  bits=4 if re.search('q[48]e',name)else 8
  row=dict(name=name,scale=scale,banks=mask.bit_count(),bit_depth=bits,vectors=levels*bits,gate=gate,variable=extra,total=23768+gate+extra+levels*bits)
  for z in rows:
   j=str(z['feedback'])+z['cfg']
   row['gain'+j]=z['increment'];row['wins'+j]=z['wins']
   if not z['feedback']:row['float'+z['cfg']]=z['cont']
  out.append(row)
 if save:save30(k+'_cards',out)
 else:assert tab30(k+'_cards')==[{q:str(w)for q,w in x.items()}for x in out]
 return out
if __name__=='__main__':
 for r in match(sys.argv[1]):print(r['name'],r['total'],*[round(r[x],5)for x in ('floatLB','floatRA','gain0LB','gain0RA','gain1LB','gain1RA')],r['wins1LB'],r['wins1RA'])
