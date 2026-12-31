"""Cross-configuration single-point checks, with no extrapolation or BD integration."""
import sys,json,csv
from pathlib import Path
from rd import summary,sha,count,decode,names,modes,dump
r,ref,exe,out=map(Path,sys.argv[1:5])
case='randomaccess_BQMall_s400_f3_q37'
rows=[]
for m in names:
 d=(ref/'ra' if m<5 else r/'cross')/case/f'v{m}'
 p=d/'stream.bin';blob=p.read_bytes()
 job=json.loads((d/'run.json').read_text())
 assert job['job']['cfg']==sha(Path('cfg/encoder_randomaccess_nx2High.cfg').read_bytes())
 assert sha(blob)==job['stream'] and job['job']['mode']==m
 oracle=r/'data'/case/'input.bin' if not m else r/'testRA'/case/modes[m][0]/'trial.bin'
 assert blob==oracle.read_bytes()
 marks,yuv,sec=summary(d/'encode.log',3,blob,60)
 expected=sha((d/'rec.yuv').read_bytes())
 if m==0:R=expected;original=marks
 assert original==marks and R==expected
 log=r/'testRA'/f'v{m}.log'; actual=r/'testRA'/f'v{m}.yuv'
 assert decode(exe,p,m,3,log,actual)==[z[-1] for z in marks]
 assert sha(actual.read_bytes())==expected
 rows.append(dict(cohort='RA_HIGH',case=case,sequence='BQMall',qp=37,frames=3,start=400,method=names[m],bits=count(blob),file_bits=len(blob)*8,
                 kbps=count(blob)*60/3000,y=yuv[0],u=yuv[1],v=yuv[2],encoder_s=sec,encoder=job['job']['sha'],md5_ok=3,sha256=sha(blob),rec=R,
                 source=('E81/ra/' if m<5 else 'E83/cross/')+case+f'/v{m}'))
for row in rows:
 row['vs_E82_pct']=100*(row['bits']/rows[2]['bits']-1)
 print(row['method'],row['bits'],row['vs_E82_pct'])
dump(out/'ra.csv',rows)
