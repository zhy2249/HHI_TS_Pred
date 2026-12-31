from pathlib import Path as P
p=P('runner.py');s=p.read_text()
assert s.count('stderr=subprocess.STDOUT')==1
s=s.replace("with open(path/log,'wb')as f:", "with open(path/log,'wb') as f, open(path/(log+'.stderr'),'wb') as errorfile:").replace("stderr=subprocess.STDOUT","stderr=errorfile")
s=s.replace("  meta=dict(status=proc.returncode,wall=time.time()-start,cpu=u.ru_utime+u.ru_stime,peak=u.ru_maxrss)","""  meta=dict(status=proc.returncode,wall=time.time()-start,cpu=u.ru_utime+u.ru_stime,peak=u.ru_maxrss)
  errorfile.flush()
  diagnostic=(path/(log+'.stderr')).read_bytes()
  if diagnostic:
   f.write(b'\\n'+diagnostic)
   f.flush()""")
p.write_text(s)
