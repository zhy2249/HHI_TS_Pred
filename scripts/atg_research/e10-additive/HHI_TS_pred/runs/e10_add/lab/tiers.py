from pathlib import Path as P
import shutil,json,sys
# The same predicates and tables serve both paths. Shortening happens before any read.
L={
 'joint':([30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18],[18,15,18,15,10,12,6,10,10,10,10,6,0,4,10,8,2,8,8,8],94),
 'short':([30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18],[18,15,18,15,10,12,4,8,10,8,8,6,0,2,10,8,0,8,8,8],95),
 'focus':([30,30,30,30,26,26,15,26,15,26,22,18,0,12,18,18,8,18,18,22],[15,12,15,12,8,10,4,8,8,8,8,4,0,2,8,6,0,6,6,8],96),
 'hybrid':([30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18],[18,15,18,15,10,12,4,8,10,8,8,6,0,2,10,8,0,8,8,8],95)
}
dest=P('tier'); lines=[];spec={}
for j,(name,(dims,caps,q)) in enumerate(L.items()):
 p=dest/name;p.mkdir(exist_ok=True,parents=True)
 for g,n in enumerate(dims):
  fn=f'{g}.add'
  (p/fn).write_text((P('lean',str(n),fn)).read_text() if n else '0 6\n')
 for g,k in enumerate(caps):assert k<=dims[g]
 if name=='hybrid':shutil.copytree('quant/heavy',p,dirs_exist_ok=True)
 (p/'short').write_text(' '.join(map(str,[q]+caps))+'\n')
 lines.append(name+' '+str(0xb390+j))
 spec[name]=[q,dims,caps]
(dest/'order.txt').write_text('\n'.join(lines)+'\n')
(dest/'plans.json').write_text(json.dumps(spec,indent=1))
s=P('lab/packreplay.cpp').read_text().replace('string name;vector','int qp=0,cap[20]{};string name;vector').replace('for(auto&b:p[g]){','int count=(!x[13]||x[13]>qp)?p[g].size():cap[g];\n   for(int z=0;z<count;z++){auto&b=p[g][z];').replace('name=n;','name=n;\n   ifstream plan(base+"/"+name+"/short");plan>>qp;for(int&c:cap)plan>>c;verify(!plan.fail(),"short path");')
P('lab/tiers.cpp').write_text(s)
