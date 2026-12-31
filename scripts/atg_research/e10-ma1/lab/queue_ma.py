from core import *
end=time.time()+1900
while not (tables/'native.csv').is_file():
 for n in ('native','compile','alts'):
  s=root/'logs'/n
  if s.is_file()and 'Traceback'in s.read_text():raise RuntimeError('check '+n)
 assert time.time()<end
 time.sleep(6)
assert len(rows(tables/'native.csv'))==14
subprocess.run([sys.executable,'-B','-u',lab/'clock_ma.py'],check=True)
