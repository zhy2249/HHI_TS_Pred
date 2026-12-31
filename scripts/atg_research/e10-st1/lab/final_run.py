from bench_st import *
from sanity import sanity
with (root/'logs'/'timebench').open('a',buffering=1)as f:
 sys.stdout=sys.stderr=f
 try:
  end=time.time()+1400
  log('waiting for native checks and clean builds')
  while not ((root/'bin/clean-H/DecoderAnalyserApp').exists() and (tables/'native.csv').is_file() and (tables/'decoded.csv').is_file() and any(r.startswith('clean-H')and r.endswith('done')for r in (root/'logs/fullbuilds').read_text().splitlines())):
   assert time.time()<end
   time.sleep(5)
  sanity()
  collect()
  summarize()
 except Exception:
  import traceback
  traceback.print_exc()
  raise
