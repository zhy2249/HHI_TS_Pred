from pathlib import Path as P
import subprocess,resource,sys
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
for c in sys.argv[1:]:
 for v in ['final0','final1','final2','check3']:
  b=P(v,'bin/release/DecoderAnalyserApp')
  d=P('tests',v+'_'+c)
  assert (d/'sha256.txt').exists()
  out=P('diag/auditdec.yuv')
  l=P('diag',v+'_'+c+'_analyzer.log')
  with l.open('wb') as logs:
   subprocess.run([str(b),'-b',d/'v.bin','-o',out,'--SEIDecodedPictureHash=1','--UpscaledOutput=2','--OutputBitDepth=10'],check=True,stdout=logs,stderr=subprocess.STDOUT)
  n=l.read_text(errors='replace').count('(OK)')
  assert n==dict(ra=41,lb=2)[c] and out.read_bytes()==(d/'enc.yuv').read_bytes()
  print('Analyzer',c,v,n)
