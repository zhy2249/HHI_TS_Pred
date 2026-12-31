from study import *
def make_scope():
 data=read(D/'atg_e10_mixed/ablation/table_bits.csv')
 terms=collections.defaultdict(list)
 for t in data:
  g=int(t['group'])
  if g not in [1,3]:continue
  for i in range(6):
   key,src=t['b'+str(i)].split('@')
   if g==1 and not key.startswith('t'):continue
   if src=='B':continue
   if src=='VMX':src='X'
   if src in ('PS','VM') or key=='t132':continue
   assert len(src)==1 and src in 'HSFVRMXPAKG'
   if src=='M':assert key.startswith('t') and int(key[1:]) in [52,53,54,55,56,57,58,*range(62,74)]
   if key=='ratio':key='ratio_L'+t['source_lines']+f'_b{i}'
   terms[src,key].append((g,t['source_lines'],i))
 rec=[]
 for item in trials[1:-1]:
  m=item['module']
  ks=sorted((v for u,v in terms if u==m),key=lambda x:int(re.search(r'[0-9]+',x)[0]))
  assert ks
  for k in ks:
   where=terms[m,k]
   rec.append(dict(run=item['run'],source=m,field=k,origin='t=texture9' if k.startswith('t')else 'G3',locations=' '.join(f'g{g}:L{l}.b{i}'for g,l,i in where)))
  print(m,len(ks),sum(len(terms[m,k])for k in ks),','.join(ks)[:108])
 assert len({x['field']for x in rec})==len(rec)
 write(S/'allowed.csv',rec)
if __name__=='__main__':make_scope()
