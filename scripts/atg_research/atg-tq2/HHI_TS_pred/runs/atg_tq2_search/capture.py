from data import *
import time
def main():
 out=R/'separable';out.mkdir(exist_ok=True)
 rows=[]
 for k in selected(['main','hold']):
    p=get(k);dest=out/(k+'.csv')
    tm=time.monotonic()
    subprocess.run([R/'optimum',p,dest,'64','0'],check=True)
    row=dict(case=k,scope=cat[k]['scope'],raw=sha(p),data=sha(dest),steps=64,elapsed=time.monotonic()-tm)
    print(k,round(row['elapsed'],2),flush=True);rows.append(row)
 save(R/'cases.csv',rows)
if __name__=='__main__':main()
