from builds import *
for group in sys.argv[1:]:
 d=make_folder(group,R/'draft/source',int(group[-1]))
 build(d,threads=3)
