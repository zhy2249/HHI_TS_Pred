from results import *
import time
def next_phase():
 need=[out/m/f'AI_{t}_q{q}' for m in modes for t in titles for q in Q]
 while True:
  if any((d/'failed.json').exists()for d in need): raise Exception('check AI')
  if all((d/'ok.json').exists()for d in need):break
  time.sleep(12)
 ok=report()
 assert len([k for k in ok if k[1]=='AI'])==24
 print(stamp(),'AI verified. Starting all 48 LB/RA paired jobs.',flush=True)
 subprocess.run([sys.executable,'-u',str(root/'lab/long.py'),'run'],check=True)
 report(strict=True)
if __name__=='__main__':next_phase()
