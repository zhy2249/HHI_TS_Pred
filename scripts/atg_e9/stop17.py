from scale3 import *
from tags6 import screen
arms17=['anchor','basic','plain','coeff','mixed','past','strip','cut','budget','block','save','untouched']
def run17():
    load()
    compile_it('stopping17')
    subprocess.run([r/'stopping17',r,','.join(screen)],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plans=[('s16_expandB','stop17_anchor',0xe933),('s16_batch','stop17_basic',0xe930),('s14_merge','s14_merge',0xe92a),('s14_plain','s14_plain',0xe92c)]
    plans.extend(('stop17_'+z,'stop17_'+z,0xec10+j)for j,z in enumerate(arms17[2:]))
    price9.rates9(plans,r/'cost17',screen,False,'s16_expandB')
    z=rows(r/'cost17/curves.csv')
    for name in arms17[2:]:
        x=[v for v in z if v['reference']=='s16_expandB'and v['method']=='stop17_'+name]
        print(name,'against 35',*[round(st.mean(float(a['bd_611_pct'])for a in x if a['scope']in tag),5)for tag in [['main'],['classB'],['history','dev32']]])
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':run17()
