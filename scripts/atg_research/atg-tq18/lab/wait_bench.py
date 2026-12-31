from runner import *
def wait():
 while True:
  if len(list(out.glob('*/*/ok.json')))==72 and (root/'tables/rotation_summary.csv').is_file() and len(read(root/'tables/rotation_summary.csv'))==6: break
  if list(out.glob('*/*/failed.json')):raise RuntimeError('see point failure')
  time.sleep(30)
 print(stamp(),'Decoder timing start',flush=True)
 subprocess.run([sys.executable,'-u',str(root/'lab/bench.py')],check=True)
 print(stamp(),'Decoder timing complete',flush=True)
if __name__=='__main__':wait()
