from compact import *
# Update only the changed syntax hooks and packed values in the already built independent images.
for g in (4,8):
 dst=root/f'slim{g}';cc=dst/'source/Lib'
 for app,t in [('Encoder','Writer'),('Decoder','Reader')]:
  for a in ['CABAC','VLC']:
   filename=app+'Lib/'+a+t+'.cpp';shutil.copyfile(proj/'source/Lib'/filename,cc/filename)
 put(cc/'CommonLib/N1Models.inl',materialize(g))
 z=run(['make','-j'],dst,'build2',env={'HHI_JOBS':'2'})
 for x in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(dst/'bin/release'/x,dst/x)
 put(meta/f'compact{g}.json',{x:sha(dst/x)for x in ['EncoderApp','DecoderApp','DecoderAnalyserApp']})
 log('release',g,z)

