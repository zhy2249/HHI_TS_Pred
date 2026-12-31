from final103 import *
for i in range(300):
    if (R/'independent/D1_curves.csv').is_file():break
    time.sleep(3)
assert (R/'independent/D1_curves.csv').is_file()
os.sched_setaffinity(0,{10})
startup()
print('all 16 native feature streams independently matched')
