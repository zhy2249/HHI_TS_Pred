from near import *
root=R/'Near'
spec=json.loads((root/'plan.json').read_text())
assert all(sha(root/a)==b for a,b in spec['hashes'].items())
for _,k,n,p in sources(DEV+PRIMARY+CHECK):
    flag=root/'priced'/k/'complete.csv'
    if not flag.is_file():continue
    expect=len(spec['modes'])*n
    try:
        ok=all(f.is_file() and b'\x00' not in f.read_bytes()and len(rows(f))==u for f,u in [(flag,expect),(flag.parent/'families.csv',expect*20)])
        points=rows(flag)if ok else []
        for v in points:
            z=root/'streams'/v['method']/k/(v['frame']+'.rbsp')
            ok=ok and z.is_file()and z.stat().st_size==int(v['bytes'])and any(z.read_bytes())
            if not ok:break
    except (OSError,csv.Error,ValueError,UnicodeError,KeyError):
        ok=False
    if not ok:
        flag.rename(flag.with_name('partial-'+str(time.time_ns())+'.csv'))
        print('affected',k)
replay('Near')
