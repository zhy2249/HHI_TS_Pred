from scope6 import *
def numof(a):return len(list(root.glob(a)))
print(time.strftime('%H:%M:%S'), 'trained',numof('work/*/ok.json'),'/98, decoders',numof('bin/*/DecoderApp.json'),'/49, packages',numof('products/*/pass.json'),'/8, native',numof('tests/*/g*/pass.json'),'/18, extra',numof('supplement/*/*.json'),'/208')
for v in ['trainLow','restartBuild','prodR','nativeLow','heldLow','priceLow','offLow','timing']:
 f=root/'log'/v
 if f.exists():
  s=f.read_bytes()[-150:].replace(b'\0',b'').decode('utf8','ignore').splitlines()
  if s:print(v,s[-1][-79:])
if (tables/'schedule.csv').is_file():
 ref={q['case']:float(q['cpu'])for q in rows(s1/'tables/decoded.csv')if q['method']=='Current'}
 plan=read('schedule');marks={d.name:{f.name for f in d.glob('*.ok')}for d in (root/'clock').glob('*')}
 a=cc.Counter();n=0
 for r in plan:
  k=r['case'];file=r['ord'].zfill(3)+'_'+r['method']+'.ok'
  if file in marks.get(k,set()):n+=1
  else:a[r['core']]+=ref[k]
 print(n,len(plan),round(n*100/len(plan),1),[(k,round(v))for k,v in sorted(a.items())])

