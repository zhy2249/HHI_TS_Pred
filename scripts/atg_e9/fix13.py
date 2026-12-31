from foundation import *
root=r/'versions/S13/HHI'
def update(part,old,new):
    k=Path('source/Lib/CommonLib')/part
    raw=(root/k).read_text()
    assert raw.count(old)==1
    final=raw.replace(old,new)
    if (w/k).read_text()not in (raw,final):raise ValueError(k)
    (w/k).write_text(final)
update('Atg9Paired.h','  if(p.mode>=25 && p.budget9.tier!=3) {','''  // The full S8 ancestry of 33/34 also applies to filter syntax preceding the first node.
  if(p.mode>=25 && p.mode!=33 && p.mode!=34 && p.budget9.tier!=3) {''')
update('Atg85Config.h','revision[]="S13"','revision[]="S13R1"')
from freeze import freeze
freeze('S13R1')
dest=r/'versions/S13R1/HHI'
for line in (root/'E9-SHA256SUMS').read_text().splitlines():
    h,k=line.split('  ',1)
    assert sha(root/k)==h
    assert (sha(dest/k)!=h)==(Path(k).name in ['Atg9Paired.h','Atg85Config.h'])
actual=(t/'actual13.py').read_text()
fp=sha(root/'E9-SHA256SUMS');target=sha(dest/'E9-SHA256SUMS')
actual=actual.replace("versions/S13'","versions/S13R1'").replace("app_info('S13')","app_info('S13R1')").replace(fp,target).replace('revision=S13','revision=S13R1').replace('from actual13 import','from actual13r import').replace("'actual13'","'actual13r'")
(t/'actual13r.py').write_text(actual)
(t/'early13r.py').write_text((t/'early13.py').read_text().replace('from actual13 import','from actual13r import').replace('confirm13','confirm13r'))
(t/'build13r.sh').write_text((t/'build13.sh').read_text().replace('S13','S13R1'))
(t/'spot13r.py').write_text((t/'spot13.py').read_text().replace('from actual13 import','from actual13r import').replace('revision=S13','revision=S13R1'))
