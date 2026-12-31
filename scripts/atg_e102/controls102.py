from native102 import *
for i in range(420):
    if (R/'W1/decoded.csv').exists():break
    time.sleep(1)
assert (R/'W1/decoded.csv').exists()
subprocess.run([sys.executable,T/'segment102.py','U1','U2','V2','V3','W1'],check=True)
for tag in ['W1','U1','V2']:
    encode(tag,1,'lowdelay_RaceHorsesC_s224_f3_q37','emission',default=True)
