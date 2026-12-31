from radius13 import *
def digest():
    return {v['case']+'-'+v['name']:v['sha256']for v in rows(r/'angles13_main/points.csv')}
def audit():
    first=digest()
    assert len(first)==396
    revenue()
    execute(screen)
    assert first==digest()
    for sc,k,n,p in inventory():
        if sc in screen:
            a=rows(r/'d13_S10'/k/'detail.csv')
            assert len(a)==2*n and all(set(z)=={'case','frame','group','n','S10','scalar','radial','local','level','sig','first','prefix','few'}and z['case']==k for z in a)
    (r/'angles13_main/double.json').write_text(json.dumps(first,indent=2))
    subprocess.run(['sync','-f',r],check=True)
    print('equal stream digests',len(first),flush=True)
if __name__=='__main__':audit()
