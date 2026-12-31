from pathlib import Path
import time,subprocess,sys
for i in range(330):
 if Path('ablation_results.csv').exists() and Path('control.csv').exists():
    if len(Path('control.csv').read_text().splitlines())==9:
        time.sleep(2)
        subprocess.run([sys.executable,'-u','cost2.py','run'],check=True)
        break
 time.sleep(1)
else:raise RuntimeError('new verified feedback records missing')
