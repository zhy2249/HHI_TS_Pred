from clinic import *
def scan(k):
 m='g3'
 try:check((m,k)); return True
 except Exception as ex:
  log=out/m/k/'log'
  print('FAIL',k,log.read_text(errors='replace').count('(OK)')if log.exists() else repr(ex),flush=True)
  return False
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 ret=list(pool.map(scan,testcases))
print('ok',sum(ret))
