from combine import *
import land,land2,more,shutil,freeze,time
def status(unit):
    z=subprocess.check_output(['systemctl','--user','show',unit,'-p','ActiveState,Result'],text=True)
    return dict(v.split('=',1)for v in z.splitlines())
import os,sys
def wait(unit):
    while True:
        z=status(unit)
        if z['ActiveState']=='inactive':assert z['Result']=='success';return
        if z['ActiveState']=='failed':raise RuntimeError(z)
        time.sleep(4)
def acquire(tag):
    more.extend(tag)
    tasks=[v for v in inventory()if v[0]==tag]
    for mod in (land,land2):
        with futures.ThreadPoolExecutor(2)as pool:list(pool.map(mod.run,tasks))
    for exe,params in [('basis',[]),('prj',['s1']),('temporal9',['s2'])]:
        subprocess.run([r/exe,r,tag,*params],check=True,env=dict(clean(),OMP_NUM_THREADS='3'))
        subprocess.run(['sync','-f',r],check=True)
    more.refresh(tag)
    price('actual_'+tag,[tag],'s1_med')
def check():
    load()
    tags=[sc for sc in ('main','classB','history','dev32','unseen32','freshB','market') if sc in set(k[0]for k in inventory())]
    for name,n in [('s2_med',6),('s2_high',5),('s2_lite',7)]:
        check_native.batch(name,r/'versions/S2/DecoderApp',n,tags)
        subprocess.run(['sync','-f',r],check=True)
    print('all S2 stages checked',tags)
if __name__=='__main__':
    if 'prepare'in sys.argv:
        wait('atg-e9-s2make')
        assert (r/'buildS2.log').read_text().count('Built target ')>=12
        freeze.freeze('S2',True)
        subprocess.run(['sync','-f',r],check=True)
        load()
        for name,v in [('s2_med',6),('s2_high',5),('s2_lite',7)]:
            check_native.batch(name,r/'versions/S2/DecoderApp',v,['main'],2)
        print('smoke ready',flush=True)
    if 'unseen32'in sys.argv:
        subprocess.run([sys.executable,t/'extend.py','unseen32'],check=True)
        acquire('unseen32')
    if 'audit'in sys.argv:check()
