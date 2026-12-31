from runner import *
cc=root/'compile'
proofs=[]
for m in ['Current','off','B0','D0']:
 for c in ['AI','LB']:
  d=root/'smoke'/m/(c+'27_a')
  if (d/'ok.json').is_file():
   z=load(d/'ok.json');p=load(d/'plan.json')
   e=(d/'enc.log').read_text()
   assert z['stream']==sha(d/'stream.bin') and z['plan']==sha(d/'plan.json')
   assert z['md5']==z['n'] and sha(d/'dec.log')==z['decoded']
   assert sha(exe(m,'Encoder'))==p['enc']
   a=re.findall(r'^TQ18-\w+ hidden=(\d+) changed=(\d+)',e,re.M)or[('0','0')]
   proofs.append(dict(method=m,cfg=c,qp=27,size=128,frames=z['n'],hidden=sum(int(h)for h,f in a),changed=sum(int(f)for h,f in a),hashes=z['md5'],stream=z['stream'],recon=z['recon']))
write(root/'tables/smoke.csv',proofs)
assert proofs[0]['stream']==proofs[1]['stream'] and proofs[0]['recon']==proofs[1]['recon']
checks=[]
for s,d in [('Current','B0'),('Current','D0'),('B0','D0'),('D0','B0'),('off','B0'),('off','D0'),('B0','off'),('D0','off')]:
 a=root/'smoke'/s/'AI27_a'/('wrong_'+d+'.log')
 text=a.read_text()
 assert 'TQ18'in text and 'POC    0'not in text
 checks.append(dict(stream=s,decoder=d,position='SPS',status='rejected',log_hash=sha(a)))
write(root/'tables/incompatible.csv',checks)
print('verified',len(proofs),'smokes',len(checks),'rejections')
