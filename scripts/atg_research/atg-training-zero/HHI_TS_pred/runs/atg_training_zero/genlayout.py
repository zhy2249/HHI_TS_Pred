from layout import *
T=H/'source/App/CabacModelTraining'
def gen():
    a=extract();groups=[]
    for g in (2,3):
        modes=('limited','request')if g==2 else ('additiveShort','additive')
        p=[];n=0
        for j in range(20):
            if (modes[1],j)not in a:continue
            end,full=a[modes[1],j];top,head=a.get((modes[0],j),(0,[]))
            assert head==full[:len(head)]
            for b,segment in [(top,head),(end-top,full[len(head):])]:
                if not segment:continue
                assert [i for i,step in segment]==list(range(n,n+len(segment)))
                assert all(step in (1,2,4,8)for _,step in segment)
                p.append(f'  {{{n:3d}, {-b:3d}, "'+''.join(str(step)for i,step in segment)+'"},')
                n+=len(segment)
        assert n==(286 if g==2 else 292)
        groups.append(f'constexpr Segment group{g}[] = {{\n'+'\n'.join(p)+'\n};')
    synced(T/'ZeroLayout.inc','''// Derived from the fixed part<shift>, weight<step> and intercept literals
// in E10Models.inl. No values from E10ModelWeights.inl are used here.
// Each row covers a disjoint prefix or extension of the short/full paths.
// Columns: first table, required positive sum, step for each table.
'''+'\n'.join(groups)+'\n')
if __name__=='__main__':gen()
