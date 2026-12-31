from runner import *
def detail():
 g={};err=[]
 for d in sorted(out.glob('*/*')):
  if not(d/'plan.json').exists():continue
  u=load(d/'plan.json');k=u['mode'],u['cfg']
  z=g.setdefault(k,[0,0,0,0,[]])
  st=(d/'enc.log').read_text(errors='replace') if (d/'enc.log').is_file()else''
  x=encframes(st);z[0]+=int((d/'ok.json').exists());z[1]+=len(x);z[2]+=1;z[3]+=u['n']
  if (d/'failed.json').exists():err.append(d.name)
  if not (d/'ok.json').exists():z[-1].append('%s%d:%d'%(u['seq'][0],u['qp'],len(x)))
 print(stamp(), 'errors',err)
 for k,v in g.items():print(' '.join(k),*v)
if __name__=='__main__':detail()
