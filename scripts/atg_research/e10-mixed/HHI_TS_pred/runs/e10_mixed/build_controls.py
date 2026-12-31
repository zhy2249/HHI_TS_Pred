from builds import *
for i in [2,0]:
 d=make_folder(f'mix{i}',R/'draft/source',i)
 build(d,threads=3)
