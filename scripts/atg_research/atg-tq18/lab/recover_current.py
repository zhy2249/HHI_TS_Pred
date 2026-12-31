from protect import *
d,u=makejob('Current','LB','RaceHorsesC',22,0)
x=root/'restart-failed'/'Current'/d.name
assert (d/'failed.json').is_file()and '-11' in load(d/'failed.json')['error']and (d/'snapshot.json').is_file()and not (d/'ok.json').is_file()and not x.exists()
x.parent.mkdir(exist_ok=True,parents=True)
d.rename(x)
protect('Current','LB','RaceHorsesC',22,0)
