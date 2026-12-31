from twelve import *
def sections():
 before=tab8('memory');m8=tab9('memory')
 assert next(u['base']for u in before if u['label']=='567')==next(u['base']for u in m8 if u['label']=='567')
 rows=[]
 for version,target,files in [('11',work11,['Read11','obj/core.o']),('12',work12,['Read12','obj/core.o'])]:
  for k in files:
   f=target/k;out=subprocess.check_output(['size','-A',str(f)]).decode()
   def agg(prefix):
    return sum(int(s.split()[1]) for s in out.splitlines()if s.startswith(prefix))
   rows.append(dict(version=version,file=k,bytes=f.stat().st_size,text=agg('.text'),rodata=agg('.rodata'),sha256=sha(f)))
 save12('sections',rows)
 print([x['text']for x in rows])
if __name__=='__main__':sections()
