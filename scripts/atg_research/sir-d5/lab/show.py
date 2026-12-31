from metrics import *
def pre(mid,*names):
 for name in names:
  z=get(f'{name}_pre{mid}')
  for cfg in ['LB','RA']:
   u=[r for r in z if panel[int(r['id'])]['cfg']==cfg]
   if not u:continue
   for k0 in ['reg','ep']:
    sub=[r for r in u if (int(r['role'])==37)==(k0=='ep')]
    def gain(a,b):
     n=len(set(q['id']for q in sub))
     return round(100*sum((float(q[a])-float(q[b]))/float(panel[int(q['id'])]['ref_bits'])for q in sub)/n,4)
    print(name,cfg,k0,'B8',gain('old','b8'),'relative to 567',*[gain('old',k) for k in ['ideal','p25','p50','p75','p100','add25','add50','add75','add100','blend']])
if __name__=='__main__':pre(*sys.argv[1:])
