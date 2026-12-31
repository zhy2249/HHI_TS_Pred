from twentythree import *
def generate():
 old=(lab21/'ctc21.py').read_text()
 k=old[old.index('def origin('):old.index('def check_executables()')]
 s='''from twentythree import *
from bvi23 import cand,exe,codes
import ctc21 as base
from ctc21 import match,points,prior,previous,where,payload,count,signal,time,cf
from seal23 import seal
wk=work23;dist=pub23;srcdir=lab23;take=tab23;export=save23;tb=tb23
old=tab21('ctc')
index={(r['cid'],r['label']):r for r in old}
frozen=cand
labels=base.labels+frozen
parent_dir=base.data_dir
decoders={**base.decoders,**{k:exe(k)for k in frozen},'Fuse22':work22/'Fuse22'}
identities={**base.identities,**{k:'0x%04X'%n for n,k in codes.items()if k in frozen}}
'''+k+'''
manifest={}
def check_executables():
 assert seal()=='1f5746b1c93497b2736a385b6a65748db4d7d1b1fa28baa2513ab3900e33daf5'
 base.check_executables()
 assert len(tab23('review'))==245 and len(index)==440 and len(frozen)==4
 serial={k:sha(a)for k,a in decoders.items()}
 assert serial['Fuse22']==json.loads((pub22/'frozen.json').read_text())['files']['path22/work/Fuse22']
 assert all(serial[r['label']]==r['app'] for r in tab23('pre'))
 assert all(serial[r['label']]==r['decoder']for r in old)
 serial.update(prev=sha(pub21/'matrix21.json'),writer=sha(work23/'replay23'),panel=sha(tb21/'panel.csv'),check=sha(tb23/'review.csv'),design=sha(dist/'frozen.json'),anchor=sha(tb21/'ctc.csv'))
 lock=dist/'matrix23.json'
 if not lock.exists():put(lock,json.dumps(serial,indent=2)+'\\n')
 assert json.loads(lock.read_text())==serial
 export('panel',points)
 manifest.update(serial)
'''
 s+=old[old.index('def baseline(x):'):]
 s=s.replace('labels[:6]','base.labels').replace('matrix21','matrix23').replace("sha(pub21/'matrix23.json')","sha(pub21/'matrix21.json')").replace('replay21','replay23')
 s=s.replace("if mode in ('Share21',","if mode in (*frozen,'Share21',")
 # local baseline() also names its bitstream base
 s=s.replace('for label in base.labels:', 'for label in labels[:-4]:')
 s=s.replace('if mode in (*frozen,','if mode in (*frozen,')
 put(lab23/'ctc23.py',s)
 q=(lab21/'rd21.py').read_text()
 q='from twentythree import *\nwk=work23;dist=pub23;srcdir=lab23;take=tab23;export=save23;tb=tb23\n'+q[q.index('sys.path.insert'):]
 q=q.replace("'Thin21','Share21']","'Thin21','Share21','Pulse23','Trim23','Small23','Mini23']")
 i=q.index('pairs=');q=q[:i]+"""pairs=[(n,'Current')for n in ids[1:]]+[(n,'567')for n in ids[2:]]+[(n,r)for n in ids[10:]for r in ids[2:10]]+[(k,y)for i,k in enumerate(ids[10:],10)for y in ids[10:i]]
"""+q[q.index('def project('):]
 put(lab23/'rd23.py',q)
if __name__=='__main__':generate()
