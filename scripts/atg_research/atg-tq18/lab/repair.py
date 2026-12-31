from bounded import *
def recover(m,c,t,q,core):
 d,u=makejob(m,c,t,q,core);assert u==load(d/'plan.json')
 if (d/'ok.json').exists():return checked(m,c,t,q,core)
 assert load(d/'enc.log.time.json')['status']==0
 src=(d/'enc.log').read_text(errors='replace')
 # Reorder known, interleaved diagnostic text only if necessary. Preserve original.
 if len(encframes(src))!=u['n'] or (m!='Current' and not re.search(r'^TQ18-\w+ hidden=',src,re.M)):
  pattern=r'TQ18-(?:B0|D0) (?:hidden=\d+ changed=\d+ check=[0-9a-f]+|SPS write b18[12])\n'
  lines=re.findall(pattern,src)
  corrected=re.sub(pattern,'',src)+'\n'+''.join(lines)
  assert len(encframes(corrected))==u['n'] and len(lines)>0
  assert not (d/'enc.log.mixed').exists()
  (d/'enc.log').rename(d/'enc.log.mixed')
  (d/'enc.log').write_text(corrected)
 if (d/'dec.log').exists():
  if (d/'dec.yuv').exists():
   assert sha(d/'dec.yuv')==sha(d/'enc.yuv')
  for f in ['dec.log','dec.log.time.json','dec.log.pid.json']:
   if (d/f).is_file():
    assert not (d/(f+'.mixed')).exists();(d/f).rename(d/(f+'.mixed'))
 run(u['decode'],core,d,'dec.log')
 raw=(d/'dec.log').read_text(errors='replace')
 assert len(re.findall(r'^POC\s*(\d+) .*?\[MD5:([\w,]+),\(OK\)\]',raw,re.M))==u['n']
 z=verify(d,u)
 assert sha(d/'stream.bin')==z['stream']
 checked(m,c,t,q,core)
 print(stamp(),'Rechecked',d.parent.name,d.name,z['md5'],z['bits'],z['cpu'],flush=True)
 return z
if __name__=='__main__':
 for x in long6.order():
  if x[1:4]==('LB',sys.argv[1],22):recover(*x)
