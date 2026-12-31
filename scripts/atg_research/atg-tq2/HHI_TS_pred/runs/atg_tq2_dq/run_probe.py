from ref import *
def trial(k):
    folder=R/'observe'/k
    a=run(k,R/'MeasureDQ',folder,source(k))
    a['table']=sha(folder/'costs.csv')
    (folder/'receipt.json').write_text(json.dumps(a,indent=1))
    print(k,a['frames'],a['table'][:12],flush=True)
if __name__=='__main__':
    for k,x in cat.items():
        if x['scope'] in sys.argv[1:] and int(x['qp'])in (22,37):trial(k)
