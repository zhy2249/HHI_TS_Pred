# Optional work balancing: identical estimator, same inputs and order within each independent task.
from params import *
while not (models/'h28_3.json').is_file():time.sleep(3)
import train
def put_once(path,z):
 staged=path.with_suffix('.side')
 put(staged,z)
 if path.exists():assert sha(staged)==sha(path)
 else:os.replace(staged,path)
train.put=put_once
train.order=lambda:[28,26,25,24,22,21,20]
train.fit(0)
