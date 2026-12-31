import shutil,sys
from pathlib import Path as P
# w,m,s select different bit-test budgets, X = bypass
plans=dict(bal="wwwwmmmmsmm" + "sXsXms" + "sXs",fast="mmmmmmmsmsm" + "XXXXXs" + "XXs")
plans['bal']='wwwwmmmmsmm'+'sXsXmX'+'sXm'
plans['fast']='mmmmsmmsmsm'+'XXXXsX'+'XXs'
for name,plan in plans.items():
 assert len(plan)==20
 d=P('vrm')/name;d.mkdir(exist_ok=True);total=0
 for i,t in enumerate(plan):
  f=str(i)+'.bound'
  if t=='X':s='0 6\n'
  else:s=(P('vrm',dict(w='wide',s='small',m='mid')[t],f)).read_text()
  total+=int(s.split()[0]);(d/f).write_text(s)
 print(name,plan,total)
