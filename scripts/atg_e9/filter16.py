from project16 import *
p16={31:'main',32:'batch',33:'light',34:'expand',35:'expandB'}
names16=[('s16_'+name,'fast16_'+name,i)for i,name in p16.items()]
def make():
    inverse=(t/'read11.inc').read_text().split('inline int transform(')[0]+'}\n'
    (t/'inverse16.inc').write_text(inverse)
    header='// Joint projection on conditional residuals observed before the next decision.\n'
    checks=[]
    for key,label,cols,decl in [(26,'clock','mainWeights','Weight'),(28,'clock','plainWeights','Weight'),(26,'family','batchWeights','BatchWeight')]:
        j=list(axes).index(label)
        weights=np.fromfile(target16/f'lin{key}.i16','<i2').reshape(-1,40,24)[j].astype(np.int64)
        assert not np.count_nonzero(weights[:,[j for j in range(24)if j not in axes[label]]])
        projected=weights[:,axes[label]]
        assert projected.shape==(40,3 if label=='family'else 7)
        result=projected.tolist()
        header+=f'inline constexpr {decl} {cols}[40]={{\n'
        for h,v in enumerate(result):
            bound=sum(abs(z)*[8192,65536,524288][idx%3] for idx,z in zip(axes[label],v))
            assert bound+262144<2**31
            checks.append(dict(model=cols,index=h,absolute_upper=bound,weights=len(v)))
            header+='  {'+','.join(map(str,v))+'},\n'
        header+='};\n'
    (t/'Atg9FilterWeights.inc').write_text(header)
    save(r/'bounds16.csv',checks)
    print('bounded',max(x['absolute_upper'] for x in checks))
    compile_it('range16')
def run(tags,kind):
    load()
    subprocess.run([r/'range16',r,','.join(tags),kind],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s14_merge','s14_merge',0xe92a),('s14_plain','s14_plain',0xe92c),('s14_peak','s14_peak',0xe92e)]+[(x,k,0xe910+v)for x,k,v in names16]+[('expanded_base','fast16_extra',0xeb21)]
    price9.rates9(plan,r/('cost16_'+kind),tags,False,'s14_merge')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':make();run(screen,'dev')
