from native import *
tag=sys.argv[1]
log=R/(tag.lower()+'build.log')
limit=time.time()+480
while time.time()<limit:
    s=log.read_text(errors='ignore')
    if 'error:' in s:raise ValueError('build failed')
    if 'Built target EncoderApp'in s and 'Built target DecoderAnalyserApp'in s and 'Built target DecoderApp'in s and 'gmake[1]: Leaving' in s:break
    time.sleep(2)
else:raise ValueError('check build')
inventory(tag)
validate(tag,True,3)
validate(tag,False,3)
