"""Recover only missing native positions in failed lanes. Never write a live point."""
from fresh103 import *
import fcntl
def handle(record,tag,quarantine):
    home=folder/tag/record['case']
    def active():
        for x in P('/proc').glob('[0-9]*/cwd'):
            try:
                if x.resolve()==home:return True
            except (OSError,RuntimeError):pass
        return False
    with (folder/f"{tag}-{record['case']}.lck").open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if not (home/'verified.json').is_file():
            assert not active(),str(home)
            if home.exists()and quarantine:
                backup=R/'failed-checkpoint'/(tag+'-'+home.name+'-'+str(time.time_ns()))
                backup.parent.mkdir(exist_ok=True);home.rename(backup)
        try:run((tag,record))
        except subprocess.CalledProcessError:
            if active() or (home/'verified.json').is_file():raise
            backup=R/'failed-checkpoint'/(tag+'-'+home.name+'-'+str(time.time_ns()))
            backup.parent.mkdir(exist_ok=True);home.rename(backup)
            print('unusable checkpoint, repeating incomplete point',home.name,flush=True)
            run((tag,record))
if __name__=='__main__':
    tag=sys.argv[1]; mid='mid'in sys.argv;plans=define()
    if mid:plans=[x for x in plans if x['qp']in (27,32)]
    os.environ['E103_LANE']='0'
    def single(x):
        core=x['cpu_id'] if not mid or x['title']=='RaceHorsesC'else x['cpu_id']+4 if x['cpu_id']==6 else 4
        os.sched_setaffinity(0,{core})
        y=x.copy();y['cpu_id']=core
        handle(y,tag,'fresh'in sys.argv and x['title']=='RaceHorsesC')
    with futures.ThreadPoolExecutor(4 if mid else 6)as pool:list(pool.map(single,plans))
    if mid:
        for i in range(180):
            if all((folder/tag/x['case']/'verified.json').exists()for x in define()):break
            time.sleep(5)
        assert all((folder/tag/x['case']/'verified.json').exists()for x in define())
    start(tag)
