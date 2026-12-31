from scope6 import *
# Only isolate unusable checkpoints in the N1-V6 scratch tree.
def isolate(f):
 if not f.exists():return
 dst=root/'recovered'/str(int(time.time()))/f.relative_to(root);dst.parent.mkdir(exist_ok=True,parents=True)
 log('isolate',f.relative_to(root));f.rename(dst)
for f in root.glob('work/*/ok.json'):
 if not f.stat().st_size:isolate(f);continue
 r=rd(f)['row'];q=bankname(int(r['mode']),int(r['bank']))
 if not q.is_file()or sha(q)!=r['model']:isolate(f)
for f in meta.glob('t-*.json'):
 if not f.stat().st_size:isolate(f)
for f in list(root.glob('objects/**/ok.json')):
 if not f.stat().st_size:isolate(f.parent);continue
 z=list(f.parent.glob('*.cpp.o'))
 if len(z)!=1 or sha(z[0])!=rd(f)['object']:isolate(f.parent)
for f in list(bin0.glob('*/DecoderApp.json')):
 if not f.stat().st_size or sha(f.parent/'DecoderApp')!=rd(f)['sha']:isolate(f.parent)
for f in (root/'plain',root/'off'):
 for q in f.glob('build/**/*.o'):
  if q.stat().st_size<64 or subprocess.run(['readelf','-h',q],capture_output=True).returncode:isolate(q);isolate(q.with_name(q.name+'.d'))
for f in (root/'plain',root/'off'):
 for q in list(f.glob('build/**/*.o.d')):
  if not q.stat().st_size:isolate(q)
for v in read('areas'):
 k=v['case'];assert sha(traces/k/'area.dat')==v['sha']and sha(trace(k))==v['archive']
for v in read('inputs'):assert sha(models/(v['key']+'clip'+v['bank']))==v['sha']
for t in [0,1]:
 f=models/f'datatwo{t}'
 assert sha(f)==['3a8c13595c49cfd3720032e0f984cbaee870bcfa791347670d6174ff60512071','cdb7631c835696cc33076089a4c316b0a878c0ff0cc9d1cb778ac1d5e7e4d094'][t]
log('validated')
