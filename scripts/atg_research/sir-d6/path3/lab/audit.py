from proj import *
def audit():
 old=root/'path2'
 frozen=json.loads((old/'release/frozen.json').read_text())
 for path,expected in frozen['basis'].items():assert sha(root/path)==expected,path
 assert len(co)==137 and len({r['seq']for r in co.values()})==29
 assert all(len({x['part']for x in v})==1 for v in by(co.values(),lambda q:q['seq']).values())
 rows=[]
 for split in ['train','select','check']:
  groups=load('aux_'+split)
  for g in groups:
   i=g['i'];v=co[i];assert g['part']==v['part']==split
   path=d5/'bvi'/i.zfill(3);q=work/'bvi'/i.zfill(3)
   for f,sig in [(path/'sample.rich',v['rich']),(path/'sample.extra',v['extra']),(q/'fields.bin',g['aux'])]:
    assert sha(f)==sig,f
    with f.open('rb')as h:os.posix_fadvise(h.fileno(),0,0,os.POSIX_FADV_DONTNEED)
   rows.append(dict(**v,aux=g['aux']))
  export('source',rows);print(split,len(groups),sum(int(x['n'])for x in groups),flush=True)
if __name__=='__main__':audit()
