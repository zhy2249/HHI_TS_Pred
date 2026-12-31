from ref import *
def one(k):
    dest=R/'real'/k
    receipt=run(k,R/'Shadow',dest,source(k));receipt.update(table=sha(dest/'costs.csv'))
    (dest/'receipt.json').write_text(json.dumps(receipt,indent=2))
    print(k,receipt['table'][:13],flush=True)
if __name__=='__main__':
 for k,x in cat.items():
    if x['scope']in sys.argv[1:] and int(x['qp']) in (22,37):one(k)
