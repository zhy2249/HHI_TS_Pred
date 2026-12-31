from native import *
def run():
    dest=R/'projected/cross'
    exe=checkapp('U3p');seq=[];data=[]
    for v in rows(R/'independent/points3.csv'):
        if v['name']!='U3':continue
        k=v['case'];base=R/'independent/U3'/k
        s=(base/'encoder.log').read_text()
        md=re.findall(r'\[MD5:([a-f0-9,]+)\]',s);assert len(md)==3
        here=dest/k;write(here/'ready.json',json.dumps(dict(md5=md)))
        assert sha(base/'stream.bin')==v['sha256']
        seq.append((exe,1,base/'stream.bin',here,k,3,here,v['recon']))
    old=baseline()
    for sc,k,n,p in sources(['classB','freshB']):
        seq.append((exe,1,R/'B/deep/streams/deep'/k/'stream.bin',dest/k,k,n,p,old[k]))
    with futures.ThreadPoolExecutor(4)as pool:
        data=list(pool.map(lambda x:decode('U3p',*x),seq))
    assert len(data)==20
    dump(dest/'receipts.csv',data)
    print(len(data),sum(x['md5']for x in data));sync()
if __name__=='__main__':run()
