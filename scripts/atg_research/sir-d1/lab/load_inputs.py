from base import *
from time import time
def init():
 required=[]
 def cp(f,tag='',known=None):
  digest=sha(f)
  if known:assert digest==known
  tag=tag or f.name
  shutil.copyfile(f,meta/tag)
  required.append(dict(file=tag,sha256=digest,bytes=f.stat().st_size))
 cp(e4/'source/Lib/CommonLib/AtgE4Table.inc')
 cp(directory/'ma1/syntax.csv')
 cp(directory/'nj3/tasks/review.csv')
 cp(q/'metadata/m30.h',known='aec954e9ed5d93eccb0148e4a7bf83f92761cbbaea10f38686bbcf83d9cda0e9')
 for n in ['data.h','q1_data.h']:cp(q/'metadata'/n)
 for n in ['family.h','E10Probability.h']:cp(q/'lab'/n)
 for r in nj3('banks'):
  if r['file']in ['N4_final_Wide','N5_final_Free']:cp(nj/'models'/r['file'],known=r['sha'])
 for r in q2('banks'):
  if r['id']in ('2','22','16','35'):cp(q/'models'/r['name'],known=r['sha'])
 for n in ['E10Models.inl','Contexts.h','CommonDef.h']:
  path='source/Lib/CommonLib/'+n
  cp(q/'HHI'/path,known=next(r['now']for r in q2('files')if r['file']==path))
 save('files',required)
 save('cases',q2('cases'));save('routes',[r for r in q2('modes')if r['name']in ('S-F','V-F','R-F')])
 z,odds=sparse()
 pairs=[(int(x),int(y))for x,y in re.findall(r'\{(\d+),(\d+)\}',(meta/'E10Probability.h').read_text().split('oddsRatio[97] = {')[1].split('};')[0])]
 assert odds==[(512*(2*r+1)*n)//((2*r+1)*n+(1023-2*r)*d)for n,d in pairs for r in range(512)]
 assert fam()==list(map(int,(meta/'family.h').read_text().split('family[1362]={')[1].split('}')[0].rstrip(',\n ').split(',')))
 write(meta/'edges.txt',''.join(f'{c} {j} {h} {w}\n'for (c,j,h),w in sorted(z.items())))
def inputs():
 begin=time();proof=idx(q2('proof'),'case')
 extra=idx([z for z in nj3('test')+nj3('later')if int(z['part'])==0],'case','family')
 records=[];lines=[]
 for case,c in ctcs().items():
  stage=c['window'];k=case
  e=p/'e10-st2/traces'/k/'events.dat'
  if stage=='hold'and (p/'e10-n1v5/hold'/k/'events.dat').is_file():e=p/'e10-n1v5/hold'/k/'events.dat'
  bank=p/('e10-r1-split'if stage=='main' else 'e10-r1-splitflag')/'work'/k/'banks.dat'
  n1=p/'e10-n1-joint/work'/k/'n1.dat'
  dr=nj/'raw'/k
  if stage=='later':e=dr/'events.dat';bank=dr/'banks.dat';n1=dr/'n1.dat'
  f=[e,bank,n1,dr/'g4.dat',dr/'g5.dat',q/'wire'/k/'g2.dat',q/'wire'/k/'g3.dat']
  want=proof[k,];assert want['source']==c['source']
  h=[want[j]for j in ['events','banks','N1']]+[extra[k,j]['sha'] for j in ['4','5']]+[want[j]for j in ['q06','q14']]
  row=dict(case=k,source=c['source'])
  for name,path,ref in zip('events banks n1 n4 n5 q06 q14'.split(),f,h):
   assert sha(path)==ref,(path,ref)
   row[name]=ref
  records.append(row)
  lines.append(' '.join([k,c['frames'],c['ref_bits'],*[str(x) for x in f]])+'\n')
  if len(lines)%16==0:print(len(lines),round(time()-begin,1),flush=True)
 assert len(lines)==64
 save('inputs',records);write(work/'list.txt',''.join(lines))
if __name__=='__main__':init();inputs()

