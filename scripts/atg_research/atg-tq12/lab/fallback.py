from report import *
def main():
 details=[]
 for p in ['B','D','P4']:
  for t in group(F,p):
   i=int(t['i']);bits=int(Q(i)['totalBits'])
   w,h=(1280,720)if i in (2,3,5)else(832,480)
   cap=(w*h)//64;assert t['gross']<=cap
   price=cap.bit_length()
   details.append(dict(pool=p,i=i,fr=int(t['fr']),allowed=cap,reserve=price,paid=t['savePct'],one=(max(0,t['save']+1-price)-1)*100/bits,prop1=t['savePct']-.1*t['changed']*100/bits,prop2=t['savePct']-.25*t['changed']*100/bits))
 write('repair',details)
 for p in ['B','D','P4']:
  print(p,[round(sum(v[k]for v in details if v['pool']==p)/6,6)for k in ['paid','one','prop1','prop2']])
 print([(p,sum(r['work']for r in group(T,p)),sum(r['visits']-r['n']for r in group(T,p)))for p in ['B','P4','D']])
if __name__=='__main__':main()
