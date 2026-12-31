from pathlib import Path as P
import json
base=P('lanes')
kinds={'node': {0,1,2,3,11,14}, 'mode': {0,1,2,3,4,5,8,9,11,14,17,18,19}, 'res': {7,10,11,13,14,16},'safe': set(range(20))-{6,10,12,13,16},'all':set(range(20))}
for k,keep in kinds.items():
 dest=base/k;dest.mkdir(exist_ok=True,parents=True)
 qp,*cap=map(int,P('retrained/joint/short').read_text().split())
 for i in range(20):
  src=P('balanced/heavy') if i in keep else P('retrained/joint')
  name=str(i)+'.add';raw=(src/name).read_text()
  if i in keep:cap[i]=int(raw.split()[0])
  (dest/name).write_text(raw)
 (dest/'short').write_text(' '.join(map(str,[qp]+cap))+'\n')
(base/'order.txt').write_text(''.join(f'{k} {0xB398+j}\n'for j,k in enumerate(kinds)))
s=P('lab/packfit.cpp').read_text()
s=s.replace(' vector<A> obs(raw.size());',' int qplim=0,fams[20]{};ifstream plan(src+"/short");plan>>qplim;for(int&x:fams)plan>>x;verify(!plan.fail(),"short");\n vector<A> obs(raw.size());')
s=s.replace('int idx=0;int b=0;', 'if(raw[j].x[13] && raw[j].x[13]<=qplim && d>=fams[g]){address[d][j]=64;continue;}\n     int idx=0;int b=0;')
s=s.replace('auto&u=obs[j];double p=', 'if(c[j]==64)continue;auto&u=obs[j];double p=').replace('int i=c[j];','if(c[j]==64)continue;int i=c[j];').replace('obs[j].sum+=move','obs[j].sum+=move')
s=s.replace('obs.size();j++)obs[j].sum+=','obs.size();j++)if(c[j]<64)obs[j].sum+=')
s=s.replace('dest="quant/"','dest="nibble/"').replace('fs::create_directories(dest);','fs::create_directories(dest);fs::copy_file(src+"/short",dest+"/short",fs::copy_options::overwrite_existing);')
P('lab/nibble.cpp').write_text(s)
