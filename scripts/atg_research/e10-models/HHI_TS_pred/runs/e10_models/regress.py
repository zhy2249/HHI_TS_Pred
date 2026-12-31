import subprocess,re,csv,sys,concurrent.futures,hashlib,tempfile
from pathlib import Path as P
old=P(sys.argv[1]); root=P('HHI').resolve()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
rows=[r for r in csv.DictReader((old/'cert/ce_g3_old3.csv').open()) if r['method']=='g3']
assert len(rows)==len({r['case']for r in rows})==28
work=[(i,'DecoderApp') for i in rows]+[(i,'DecoderAnalyserApp') for i in rows if i['case']in ('LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q37')]
assert len(work)==30
def check(item):
 row,app=item
 video=old/'frozen/streams/dense'/row['case']/'stream.bin'
 assert video.is_file() and sha(video)==row['stream']
 with tempfile.TemporaryDirectory(dir=P.cwd(),prefix='regress-') as temp:
  dst=P(temp)/'dec.yuv'
  result=subprocess.run([root/'bin/release'/app,'-b',video,'-o',dst,'--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],cwd=temp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  txt=result.stdout.decode(errors='replace')
  assert result.returncode==0 and 'identity=0xB401' in txt and txt.count('(OK)')==int(row['frames'])==32,(row['case'],txt[-240:])
  assert dst.stat().st_size==32*3*(832*480 if 'FourPeople' not in row['case'] and 'Johnny' not in row['case'] and 'Kristen' not in row['case'] else 1280*720)
  assert sha(dst)==row['samples'],(row['case'],app,sha(dst))
  print('OK',app,row['case'],flush=True)
  return [app,row['case'],32,sha(dst)]
with concurrent.futures.ThreadPoolExecutor(5)as pool:result=list(pool.map(check,work))
with open('regression.csv','w')as o:csv.writer(o).writerows(result)
print('ok',len(result),sum(q[2]for q in result))
