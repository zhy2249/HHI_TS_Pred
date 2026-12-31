from port17 import *
def create():
 s=names(codes(shift(base(src('ctc16.py'))))).replace('matrix16.json','matrix17.json')
 s=sub(s,('path15/release/matrix15','path16/release/matrix16'),('753aec25b1a10f01218df98bd2333d74a40d8cf4a025577966c0400bca0ef5f1','2b41b90fbd86f18d6aabe644fd3538fefe8a6be3217d3780d32d59b1ab505e14'),("0xd691:'Pair17'","0xd691:'Pair17',0xd693:'One17'"),("frozen=['Lean17','Pair17']","frozen=['Lean17','Pair17','One17']"),("'Sum512':work15/'Read15','Sum384':work15/'Read15'","'Arc384':work15/'Read15','Arc512':work15/'Read15','Sum384':work16/'Read16Sum384','Sum512':work16/'Read16Sum512','One17':wk/'Read17One17'"),("identities['Sum512']='0xD65F'","identities['Arc384']='0xD65F';identities['Arc512']='0xD68F';identities['Sum512']='0xD690'"),("else work15/'ctc'/x['cid'].zfill(3)if l in ('Sum512','Sum384')","else work16/'ctc'/x['cid'].zfill(3)if l in ('Sum512','Sum384')else work15/'ctc'/x['cid'].zfill(3)if l in ('Arc384','Arc512')"),
 ("if v['label']in frozen])==4","if v['label']in frozen])==6"),("float(v['vs'+v['label'].replace('Sum','Arc')])>=-.06","float(v['vsSum384'])>=-.08"),("addresses=sha(tb/'keys_ctc.csv')","addresses=sha(tb16/'keys_ctc.csv')"),("in take('keys_ctc')","in tab16('keys_ctc')"),("addr=wk/'ctckeys'","addr=work16/'ctckeys'"),("assert len(out)==2","assert len(out)==3"),("if mode in ('Lean17','Pair17'","if mode in ('One17','Lean17','Pair17'"))
 put(lab17/'ctc17.py',s)
 s=names(shift(src('proof16.py'))).replace('ctc16 import','ctc17 import').replace('==308','==352')
 s=sub(s,('len(packets)==5','len(packets)==6'),('arc512_exact=1,added_readers=2','sum384_exact=1,added_readers=3,One17=res["One17"]["stream"]'),("for tag in ('Sum384','Lean17','Pair17')","for tag in ('Sum384','Lean17','Pair17','One17')"),("'Sum384','Sum512','PrismS'","'Sum384','Sum512','Arc512','Arc384','PrismS'"),('D6-15 identity','D6-16 identity'))
 i=s.index(' for name,reader,pattern');j=s.index('  u=file0',i)
 z=s[i:j]
 z=z[:z.index("+[('Lean17'")]+"""+[(x,y,'expected unique SIR-D6-17 identity')for x in frozen for y in frozen if x!=y]+[('One17','567','model mismatch'),('Pair17','Sum384','expected unique SIR-D6-16 identity')]:
"""
 put(lab17/'proof17.py',s[:i]+z+s[j:])
 s=names(shift(src('time16.py'))).replace('ctc16 import','ctc17 import').replace('==308','==352').replace('tb16/','tb17/')
 s=sub(s,("'Sum512','Sum384','Lean17','Pair17'","'Sum384','Lean17','Pair17','One17'"),(',vsSum512=100*tick(k)/tick("Sum512")',''),("'vsSum384','vsSum512'","'vsSum384'"))
 put(lab17/'time17.py',s)
 s=names(shift(src('noise16.py'))).replace("'Lean17','Pair17'","'Lean17','Pair17','One17'").replace("base=mode.replace('Sum','Arc')","base='Sum384'")
 put(lab17/'noise17.py',s)
 s=names(shift(src('rd16.py'))).replace("'Lean17','Pair17'","'Lean17','Pair17','One17'").replace("[('Pair17','Lean17')]","[('Pair17','Lean17'),('Pair17','One17'),('Lean17','One17')]")
 put(lab17/'rd17.py',s)
if __name__=='__main__':create()
