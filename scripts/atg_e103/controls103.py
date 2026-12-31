from native103 import *
for i in range(400):
    if all((R/m/'decoded.csv').is_file()for m in ['C1','D1','D2','D3','D4']):break
    time.sleep(2)
assert (R/'D4/decoded.csv').is_file()
subprocess.run([sys.executable,T/'segment103.py','C1','D1','D2','D3','D4'],check=True)
def test(tag):return encode(tag,1,'lowdelay_RaceHorsesC_s224_f3_q37','emission',default=True)
with futures.ThreadPoolExecutor(2)as pool:list(pool.map(test,['D1','C1','D3']))

