from scope import *
from export import export
def release():
 export()
 put(cm/'N1Score.h',(lab/'N1Score.h').read_text())
 assert sha(cm/'SplitInputs.inl')==sha(lab/'SplitInputs.inl')
 run(['g++','-std=c++17','-O3','-I'+str(cm),lab/'replay.cpp','-o',root/'bin/replay'],root/'bin','build-replay')
 put(meta/'replay.json',dict(replay=sha(root/'bin/replay'),bank=sha(cm/'N1Models.inl')))
 log('replay ready')
 while not (meta/'objects.ok').exists():
  if 'Error ' in (root/'log/objects').read_text():break
  time.sleep(2)
 (cm/'ContextModelling.cpp').touch()
 r=run(['make','-j'],proj,'final',env={'HHI_JOBS':'3'});log('main',r)
 for app in ('DecoderApp','EncoderApp','DecoderAnalyserApp'):shutil.copy2(proj/'bin/release'/app,root/'bin'/app)
 for j in (4,8):
  for _ in range(300):
   if (meta/f'compact{j}.json').exists():break
   if 'Traceback'in(root/f'log/compact{j}').read_text():break
   time.sleep(3)
  assert (meta/f'compact{j}.json').exists()
 put(meta/'release.json',{f:sha(root/'bin'/f)for f in ['EncoderApp','DecoderApp','DecoderAnalyserApp','Observer','replay']})
 log('release ready')
if __name__=='__main__':release()
