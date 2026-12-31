from transfer import *
def main():
 rows=[];abl=[]
 for g in (2,3):
    for key in keys:
        a=csvread(V/f'long/{key}/frames.csv')
        val=lambda e:np.array([float(v['Y'])for v in a if v['group']==str(g)and v['rule']==str(e)])
        y=val(0);d=val(1)-y
        assert len(d)==32
        t=load(folder(key,g,1)/'ok.json');ref=load(folder(key,g,0)/'ok.json')
        rows.append(dict(key=key,group=g,title=t['sequence'],qp=t['qp'],first=d[0],others=d[1:].mean(),positive=int((d>0).sum()),negative=int((d<0).sum()),avg=d.mean(),worst=d.min(),best=d.max()))
    for name in ['PartyScene','KristenAndSara']:
        for pos in ['all','first','following']:
            cells=[]
            for key in keys:
                t=load(folder(key,g,1)/'ok.json');ref=load(folder(key,g,0)/'ok.json')
                if t['sequence']!=name:continue
                v=next(r for r in rows if r['key']==key and r['group']==g)
                change=v['avg']if pos=='all'else v['first']/32 if pos=='first'else v['others']*31/32
                assert t['bits']==ref['bits']
                cells.append(dict(qp=t['qp'],status='measured',test_record_status='pass',anchor_record_status='pass',anchor_rate_kbps=ref['rate_kbps'],test_rate_kbps=t['rate_kbps'],**{'anchor_psnr_'+c.lower()+'_db':ref[c]for c in 'YUV'},**{'test_psnr_'+c.lower()+'_db':ref[c]+(change if c=='Y'else 0)for c in 'YUV'}))
            w=ledger.sequence_result(cells)
            abl.append(dict(group=g,title=name,profile=pos,bdY=w['bd_y_pct'],BD=w['bd_611_pct']))
 write(V/'positions.csv',rows);write(V/'separate.csv',abl)
 for z in abl:print(z['group'],z['title'],z['profile'],round(z['BD'],6))
if __name__=='__main__':main()
