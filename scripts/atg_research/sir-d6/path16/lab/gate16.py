from port16 import *
def gen():
 z=names(codes(shift(src('ctc15.py')))).replace('matrix15.json','matrix16.json')
 z=sub(z,('path13/tables/ctc','path15/tables/ctc'),('path13/release/matrix13','path15/release/matrix15'),('adeab982e213117ee83b5a863bf7c7b3a848f3202d1d5a02fdbe1ed9113df31c','753aec25b1a10f01218df98bd2333d74a40d8cf4a025577966c0400bca0ef5f1'),
 ("'Arc384':work13/'Read13','Arc512':work13/'Read13','Sum384':wk/'Read16','Sum512':wk/'Read16'","'PrismH':work13/'Read13','PrismS':work13/'Read13','Arc384':work15/'Read15','Arc512':work15/'Read15','Sum384':wk/'Read16Sum384','Sum512':wk/'Read16Sum512'"),
 ("identities['Arc384']='0xD68D'","identities['PrismS']='0xD65D';identities['PrismH']='0xD68D';identities['Arc384']='0xD65F'"),
 ("else work13/'ctc'/x['cid'].zfill(3)if l in ('Arc384','Arc512')","else work15/'ctc'/x['cid'].zfill(3)if l in ('Arc384','Arc512')else work13/'ctc'/x['cid'].zfill(3)if l in ('PrismH','PrismS')"),
 ("float(v['vsArc512'])>=-.06","float(v['vs'+v['label'].replace('Sum','Arc')])>=-.06"),
 ('signs=sha(tb12/',"addresses=sha(tb/'keys_ctc.csv'),signs=sha(tb12/"),
 (" with (w/'pack.log').open", """ u=next(r for r in take('keys_ctc')if r['i']==cid);addr=wk/'ctckeys'/cid.zfill(3)
 assert u['new']==sha(addr/'missing')and u['old']==x['extra']and u['src']==x['source'] and u['log']==sha(addr/'read.log')
 with (w/'pack.log').open"""),
 ("f12/'phase.bin'],cwd=where","f12/'phase.bin',addr],cwd=where"))
 put(lab16/'ctc16.py',z)
 z=names(shift(src('proof15.py'))).replace('ctc15 import','ctc16 import').replace('prismS_exact','arc512_exact')
 z=sub(z,('D6-13 identity','D6-15 identity'),("'Arc512','Arc384','Axis8'","'Arc512','Arc384','PrismS','PrismH','Axis8'"),("('Sum384','567','model mismatch')","('Sum384','Sum512','expected unique SIR-D6-16 identity'),('Sum512','Sum384','expected unique SIR-D6-16 identity'),('Sum384','567','model mismatch')"),('==180','==252'),('len(rec)==30','len(rec)==42'))
 put(lab16/'proof16.py',z)
 z=names(shift(src('time15.py'))).replace('ctc15 import','ctc16 import')
 z=sub(z,("['Current','567','Arc512','Sum384','Sum512']","['Current','567','Arc384','Arc512','Sum384','Sum512']"),('for step in range(6)','for step in range(7)'),('range(5)','range(6)'),('five-order','six-order'),('%5 for i in [0,1,4,2,3]','%6 for i in [0,1,5,2,4,3]'),('len(raw)==180','len(raw)==252'),('tb15/','tb16/'),('vsArc512=100*tick(k)/old,','vsArc512=100*tick(k)/old,vsArc384=100*tick(k)/tick("Arc384"),'),("'vsArc512','wallpct'","'vsArc512','vsArc384','wallpct'"))
 put(lab16/'time16.py',z)
 z=names(shift(src('noise15.py'))).replace('range(1,6)','range(1,7)')
 z=sub(z,("   ratios=", "   base=mode.replace('Sum','Arc')\n   ratios="),("d['Arc512',n]","d[base,n]"),("s('Arc512')","s(base)"))
 put(lab16/'noise16.py',z)
 put(lab16/'rd16.py',names(shift(src('rd15.py'))))
if __name__=='__main__':gen()
