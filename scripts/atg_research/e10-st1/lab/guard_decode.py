from decode import *
logfile=root/'logs/decoding'
need={r['method']for r in rows(tables/'replay.csv')}
for i in range(100):
 if all((root/'bin'/nm/'DecoderApp').is_file()for nm in need):break
 time.sleep(3)
else:raise RuntimeError('Decoder build incomplete')
time.sleep(2)
with logfile.open('w')as out:
 subprocess.run([sys.executable,'-u','-B','decode.py'],cwd=lab,stdout=out,stderr=subprocess.STDOUT,check=True)
log('verified')
