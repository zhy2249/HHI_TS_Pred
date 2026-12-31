from seven import *
import struct
def recover():
 raw=(w7/'basis7.s8').read_bytes()
 out=(w7/'out7q.s8').read_bytes()
 scale=(w7/'out7q.u8').read_bytes()
 assert len(raw)==4*147*16 and len(out)==96*49*32 and len(scale)==96*49
 assert tab7('pooled_headsq')[58]['view']=='add'
 params=bytearray()
 for j in range(49):
  for t in (0,2):
   offset=(2*147+49*t+j)*16
   params.extend(raw[offset:offset+4])
 for j in range(49):
  offset=(58*49+j)*32
  assert out[offset:offset+16]==out[offset+16:offset+32]
  params.extend(out[offset:offset+4])
 params.extend(scale[58*49:59*49]);assert len(params)==637
 return params
def fixture():
 v=recover()
 def rn(x,n):return (1 if x>=0 else -1)*((abs(x)+(1<<(n-1)))>>n)
 def group(t,g):
  return [16*u+v*g for u,v in zip(struct.unpack_from('4b',buf,8*t),struct.unpack_from('4b',buf,8*t+4))]
 buf=v
 # A single completed role (t=7), final row 127, decoded bit 1.
 d=1024-(2*127+1);a=rn(d,3+(1+4).bit_length());r=group(7,a)
 z=[rn(k,7)for k in r];w=struct.unpack_from('4b',v,392+5*4);u=sum(x*y for x,y in zip(z,w))
 return [d,a,r,z,w,u,v[588+5],rn(u,v[588+5])]
def generate():
 assert recover()==(w7/'Edge4.int').read_bytes()
 print(fixture())
 labels={r['label']:r for r in take('catalog')};records=[]
 for label,rows in by(tab7('ctc'),lambda v:v['label']).items():
  assert len(rows)==44 and len(set(r['decoder']for r in rows))==1
  model=labels['Fold16' if label=='Edge4'else label]['model']
  records.append(dict(experiment='SIR-D6-07-R1',label=label,identifier=rows[0]['identity'],model=model,extension=sha(w7/'Edge4.int')if label=='Edge4'else'',reader=rows[0]['decoder'],points=len(rows),frames=sum(int(r['checked'])for r in rows),anchor='Current',kind='frozen replay + native decode'if label=='Edge4'else 'prior verified records',scope='LB7 32f / RA C 33f',qp='22 27 32 37',scheme=sha(r7/'frozen.json')))
 save7('catalog',records)
 rows=[]
 for q in take('memory'):
  if q['label']in ('C8','Fold16','P128'):rows.append(dict(**q,added=0,front=0))
 z=next(u for u in rows if u['label']=='Fold16').copy()
 objs={q['object']for q in tab7('traffic')};assert len(objs)==1
 z.update(label='Edge4',net=int(z['net'])+637,added=637,front=6*2*(2048//4+32),object=objs.pop())
 rows.append(z);save7('memory7',rows)
 e=tab7('front7')
 for v in e:
  x=co[v['i']];v.update(seq=x['seq'],cfg=x['cfg'],gain=100*float(v['gain'])/int(x['bits']))
 save7('approx',report(e,['gain'],['type','mode','feedback']))
 mark=[]
 for kind in ['BVI','CTC']:
  for c in ['LB','RA']:
   for base in ['Current','567','C8','Fold16','A4']:
    if kind=='BVI':
     field={'Current':'total','567':'vs567','A4':'vsA4','Fold16':'vsFold16'}.get(base)
     q=[x for x in tab7('bvi_bits')if x['cfg']==c]
     b={x['i']:int(x['bits'])for x in q if x['label']==base}
     z=[mean(-float(t[field]) if field else 100*(int(t['bits'])-b[t['i']])/int(co[t['i']]['bits'])for t in a)for a in by([v for v in q if v['label']=='Edge4'],lambda v:v['seq']).values()]
    else:z=[float(x['bd_611_pct'])for x in tab7('bd')if x['cfg']==c and x['label']=='Edge4'and x['ref']==base]
    loo=[mean(z[:j]+z[j+1:])for j in range(len(z))]
    mark.append(dict(sample=kind,cfg=c,ref=base,clips=len(z),avg=mean(z),min_loo=min(loo),max_loo=max(loo),win=sum(v<0 for v in z)))
 save7('stability',mark)
if __name__=='__main__':generate()
