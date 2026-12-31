from capture import *
def generate():
    old=OLD/'source/Lib/CommonLib'
    fam=(old/'Atg82.h').read_text()
    dst=W/'source/Lib/CommonLib/E10'
    write(dst/'Family.h','#pragma once\n#include <array>\n#include <cstdint>\nnamespace e10 {\n'+fam[fam.index('constexpr unsigned familyOf'):fam.index('// Five frozen')].rstrip()+'\n}\n')
    for name in ['AtgE4.h','AtgE4Table.inc']:
        shutil.copyfile(old/name,T/name)
    shutil.copyfile(OLD/'scripts/atg_e85/writer.inc',T/'writer.inc')
    write(T/'read.inc',(OLD/'scripts/atg_e9/read11.inc').read_text().split('inline int transform')[0]+'}\n')
    compile_cpp('reference')
def price(scopes):
    subprocess.run([R/'reference',R,','.join(scopes)],check=True,env=dict(clean(),OMP_NUM_THREADS='3'))
    records=[x for sc,k,n,p in sources(scopes)for x in rows(R/'hist'/k/'errors.csv')]
    assert len(records)==sum(n for _,k,n,p in sources(scopes))
    dump(R/('audit_'+scopes[0]+'.csv'),records)
    print('baseline exact',len(records),sum(int(v['n'])for v in records),sum(int(v['ep'])for v in records),flush=True)
    sync()
def run():
    generate();price(FITTING+DEV)
    gather(PRIMARY+CHECK)
    price(PRIMARY+CHECK)
if __name__=='__main__':run()
