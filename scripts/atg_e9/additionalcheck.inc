    import struct
    prefix_data=rows(d/'prefix_points.csv')
    frames=rows(d/'prefix_original.csv')
    assert len(prefix_data)==640 and len(frames)==32
    tables={j:{} for j in range(1,9)}
    for v in prefix_data:
        n,q=int(v['frames']),int(v['qp'])
        key=(v['title'],v['name'],q)
        source=a[key];raw=stream(source).read_bytes()
        u=prefix(raw,n)
        assert hashlib.sha256(u).hexdigest()==v['input'] and v['source']==source['sha256']
        assert count(u)==int(v['bits'])
        near(count(u)*60./(1000*n),v['rate_kbps'])
        part=[z for z in frames if int(z['qp'])==q and int(z['position'])<n]
        assert len(part)==n
        for ch in 'YUV':
            ps=st.mean(struct.unpack('>d',bytes.fromhex(z['x'+ch].zfill(16)))[0] for z in part)
            near(ps,v['psnr_'+ch.lower()+'_db'])
        tables[n][key]=v
    early=rows(d/'prefix_curves.csv')
    assert len(early)==152
    for v in early:
        result=curve(tables[int(v['frames'])],v['title'],v['reference'],v['method'])
        for col in BD:near(result[col],v[col])
    for v in rows(d/'prefix_qp.csv'):
        result=curve(tables[int(v['frames'])],v['title'],v['reference'],v['method'],int(v['replaced']))
        for col in BD:near(result[col],v[col])
    print('Verified 640 prefix points, 152 prefix curves and their QP substitutions',flush=True)
