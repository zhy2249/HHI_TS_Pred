from pathlib import Path as P
import json
dest=P('mix')
# Dense residual families and mode flags: avoid nibble extraction;
# all other addresses use the independently re-trained four-bit code.
plans={'dense':{6,7,10,13,16},'resid':{10,13,16}, 'split':{0,1,2,3}}
data={}
for j,(name,keep) in enumerate(plans.items()):
 d=dest/name;d.mkdir(exist_ok=True,parents=True)
 for i in range(20):
  file=f'{i}.add'
  (d/file).write_bytes((P('lanes' if i in keep else 'nibble','mode',file)).read_bytes())
 (d/'short').write_bytes(P('lanes/mode/short').read_bytes())
 (d/'direct').write_text(' '.join(map(str,sorted(keep))))
 data[name]=0xb3a8+j
(dest/'order.txt').write_text(''.join(f'{name} {code}\n'for name,code in data.items()))
