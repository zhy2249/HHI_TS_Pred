from twentyfive import *
import numpy as np
import code25,adaptive25,emit25,pack25
def run():
 a=json.loads((pub25/'frozen.json').read_text())
 for name, rows in (('pool',code25.generate(False)[1]),('motion',adaptive25.run(False)[1])):
  f=work25/(name+'.i16');data=np.array(rows,'<i2').tobytes()
  assert hashlib.sha256(data).hexdigest()==a['files'][str(f.relative_to(root))]
  pack25.deposit(f,data)
 pack25.pack();emit25.gen()
 assert all(v==sha(root/k)for k,v in a['files'].items())
 print('Verified all frozen inputs, both integer banks, four compact packages and the writer source')
if __name__=='__main__':run()
