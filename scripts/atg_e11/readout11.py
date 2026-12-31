from report11 import *
def run():
    ranks=rows(M/'time/marginal.csv')
    groups=rows(M/'time/increment/groups.csv')
    totals={v['method']:v for v in groups if v['subset']=='overall'}
    per=rows(M/'time/increment/per_point.csv')
    costs={v['version']:v for v in rows(cost/'costs.csv')}
    bd={x['method']:x for x in rows(out/'means.csv')if x['reference']=='Current'and x['category']=='CE'}
    items=[]
    for v in ranks:
        if v['batch']!='increment':continue
        cand=v['method']
        items.append(dict(v,net=-float(bd[cand][BD[-1]]),rel=float(totals[cand]['rel']),compact=costs[cand]['compact']))
    series=[]
    for v in per:
        ref=v['method']
        if ref in ('Current','K2','W1','M4'):continue
        series.append({k:v[k]for k in ('method','title','qp','rel','ratio0','ratio1')})
    source=(T/'readout.in').read_text()
    data=json.dumps([items,series,totals],ensure_ascii=False,separators=(',',':'))
    assert '<'not in data
    write(R/'delivery/E11.html',source.replace('@@DATA@@',data));sync()
if __name__=='__main__':run()
