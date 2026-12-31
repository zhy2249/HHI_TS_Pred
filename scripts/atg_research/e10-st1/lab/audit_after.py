from audit_st import *
from metrics import access,sizes
with (root/'logs'/'rest').open('a',buffering=1)as f:
 sys.stdout=sys.stderr=f
 try:
  end=time.time()+4000
  while not (tables/'clock_summary.csv').exists():
   assert time.time()<end
   if 'Traceback' in (root/'logs/timebench').read_text():raise RuntimeError('check timer first')
   time.sleep(8)
  log('start post-timing')
  collect('all')
  access()
  sizes()
  log('end post-timing')
 except Exception:
  import traceback
  traceback.print_exc()
  raise
