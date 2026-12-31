from pathlib import Path as P
p=P('line.cpp');s=p.read_text().replace('if(v[s]+e.j<z[t])','if(variant==9) t=(k==0?0:(k==1&&t==2?0:t));\n          if(v[s]+e.j<z[t])').replace('int t=tr[4*p+s];if(variant){','int t=tr[4*p+s];if(variant&&variant<9){')
p.write_text(s)
p=P('run.py');s=p.read_text().replace('(j<=3)&(j>0)][variant]', '(j<=3)&(j>0),np.zeros_like(first)][variant]').replace('  assert np.array_equal(dg[1:]', '  if variant==9:dg=np.where((j==1)&(dg==2),0,dg)\n  assert np.array_equal(dg[1:]')
p.write_text(s)
