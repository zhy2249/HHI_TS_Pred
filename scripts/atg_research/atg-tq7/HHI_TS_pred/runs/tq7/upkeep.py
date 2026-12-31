from pathlib import Path as P
import time
for base in ['native','oracle/shadow']:
 for d in P(base).glob('**/save7'):
    for src in d.glob('ckpt_*.dmtcp*'):
        if src.is_file() and not src.is_symlink():
            src.rename(d/('pending-'+str(time.time_ns())+'.bak'))
