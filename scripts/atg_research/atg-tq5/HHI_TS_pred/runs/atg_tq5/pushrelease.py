from fifth import enhanced
import arch
from base import *
out=V/'final/HHI'
enhanced(3,1,out)
arch.package=out
arch.zip_release()
p=V/'versions.json'
assert load(p)['parent']==sha(W.parent/'CabacModelTraining-Z1-HHI.zip')
