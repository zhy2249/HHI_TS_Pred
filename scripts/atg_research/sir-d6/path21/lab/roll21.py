from port21 import *
def gen():
 s=change(view('ctc18.py'))
 i=s.index('codes=');j=s.index('def origin')
 s=s[:i]+'''from ctc18 import data_dir as parent_dir,decoders as earlier,identities as prev_ids
codes={65535:'Current',567:'567',0xd694:'Wave18',0xd698:'Sum21',0xd699:'Split21',0xd69a:'Thin21',0xd69b:'Share21'}
frozen=list(codes.values())[3:]
labels=['Current','567','A4','Sum512','Pair17','Wave18']+frozen
decoders={**earlier,**{k:wk/('Read21'+k)for k in frozen}}
identities={**prev_ids,**{key:'0x%04X'%n for n,key in codes.items()if key in frozen}}
''' + s[j:]
 i=s.index('def data_dir');j=s.index('def file0',i)
 s=s[:i]+'''def data_dir(x,l):return folder(x) if l in frozen else parent_dir(x,l)
'''+s[j:]
 s=sub(s,("path17/release/matrix17","path18/release/matrix18"),('fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3','bbade37bb805c8a2259c7447dedbc039fd1b8a2f458bafb2078aefc7548a66a3'),('in frozen])==6','in frozen])==8'),('assert len(out)==3','assert len(out)==4'),("if mode in ('Thin21'","if mode in ('Share21','Thin21'"))
 s=s.replace('labels[:5]','labels[:6]').replace('matrix18.json','matrix21.json').replace("path18/release/matrix21","path18/release/matrix18")
 put(lab21/'ctc21.py',s)
 s=change(view('proof18.py')).replace('ctc18 import','ctc21 import').replace('==352','==440').replace('len(packets)==6','len(packets)==7')
 s=s.replace('pair17_exact=1,added_readers=3,','wave18_exact=1,added_readers=4,Share21=res["Share21"]["stream"],')
 s=s.replace("for tag in ('Wave18','Sum21','Split21','Thin21')","for tag in ('Wave18',*frozen)")
 i=s.index(' for name,reader,pattern');j=s.index('  u=file0',i)
 s=s[:i]+""" for name,reader,pattern in [('Current','Sum21','expected D6-21 signal')]+[(k,'Split21','expected unique SIR-D6-21 identity')for k in ['567','A4','Wave18','Swift18','Byte18','Pair17','Lean17','One17','Sum384','Sum512','Arc512','Arc384','PrismS','PrismH','Axis8','Axis4','Pulse8','Pulse4','Scale8','Scale4','Flow8','Flow4','Proj4','Edge4','C8','Fold16','P128','Unknown']]+[(x,y,'expected unique SIR-D6-21 identity')for x in frozen for y in frozen if x!=y]+[('Thin21','567','model mismatch'),('Share21','Wave18','expected unique SIR-D6-18 identity')]:
"""+s[j:]
 s=s.replace('==252','==336').replace('==42','==56')
 put(lab21/'proof21.py',s)
 s=change(view('time18.py')).replace('ctc18 import','ctc21 import').replace('==352','==440').replace('==252','==336').replace("methods=['Current','567','Wave18','Sum21','Split21','Thin21']","methods=['Current','567','Wave18',*frozen]").replace('for step in range(7)','for step in range(8)').replace('list(range(6))','list(range(7))').replace('%6 for i in [0,1,5,2,4,3]','%7 for i in [0,1,6,2,5,3,4]').replace('six-order','seven-order').replace('tb18/','tb21/')
 put(lab21/'time21.py',s)
 s=change(view('rd18.py'));i=s.index('ids=');j=s.index('def project',i)
 s=s[:i]+"""ids=['Current','567','A4','Sum512','Pair17','Wave18','Sum21','Split21','Thin21','Share21']
pairs=[(n,'Current')for n in ids[1:]]+[(n,'567')for n in ids[2:]]+[(n,r)for n in ids[6:]for r in ids[2:6]]+[(k,y)for i,k in enumerate(ids[6:],6)for y in ids[6:i]]
"""+s[j:]
 put(lab21/'rd21.py',s)
if __name__=='__main__':gen()
