set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=lab PYTHONDONTWRITEBYTECODE=1
python3 -B - <<'PY'
from share import *
from start import init
for file in ['A25','A40','A55','B18','B30','B43']:
 shutil.copyfile(models/('t'+file+'.coeff'),models/('x'+file+'.coeff'))
 for typ in ['F8','F4','17','28']:
  if typ.startswith('F'):emit2('t'+file,typ);continue
  emit2('x'+file,typ);init(file+'_'+typ)
PY
work/atlas {A25,A40,A55,B18,B30,B43}_{17,28}
work/score2 b dev4 u{A25,A40,A55,B18,B30,B43}_{17,28} t{A25,A40,A55,B18,B30,B43}_{F8,F4}
python3 -B lab/dev.py dev4
