from core import *
def floats(t,words):return ' '.join(f"{float(t[k]):.5f}"for k in words.split())
u=read(out/'comparison_mean.csv')
for q in u:
 if q['variant'] in ['Full','Pnew','RP','P4R6','R6','P1']and q['split']in ['learn','select','eval','L26','LB8','RA1'] :print(q['split'],q['variant'],floats(q,'lo scenario hi local post alt'))
for q in read(out/'baseline_mean.csv'):
 if q['split']in ['eval','L26']:print('base',q['split'],q['I'],floats(q,'withFee withFeemin A'))
for q in read(out/'robust.csv'):
 if q['split']in ['eval','L26']:print(q['split'],floats(q,'rawPooled postPooled rawMedian header'))
for t in ['work','operators','comparison_mean','intra_mean','decode_mean']:
 print(t,*read(out/(t+'.csv'))[0].keys())
z=read(out/'work.csv')
print('budget',min(float(t['ms'])for t in z if t['ms']),max(float(t['ms'])for t in z if t['ms']))
for k in ('L26','eval'):
 for r in read(out/'decode_mean.csv'):
  if r['split']==k and r['rule']in ['4s','4pair0','4coded','4none']:print(k,r['rule'],floats(r,'raw local post alt'))
for n in [4,8,16,32]:
 a=[t for t in read(out/'identity.csv')if max(int(t['w']),int(t['h']))==n]
 print(n,[sum(int(t[k])for t in a)for k in ['tu','mts','pixels']])
