from timing103 import *
for i in range(400):
    if (R/'B4/decoded.csv').is_file():break
    time.sleep(2)
assert all(len(rows(R/s/'decoded.csv'))==48 for s in ('B1','B2','B3','B4'))
while loadcheck()or float(P('/proc/loadavg').read_text().split()[0])>1.45:time.sleep(6)
run('budget',2,['Current','W1','A1','B1','B2','B3','B4','B1_0'],True)
