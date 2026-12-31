from common104 import *
sets={'CE32':PRIMARY,'CE3':DEV,'alt3':['hold'],'alt32':['extra']}
def study(roster,out,groups,baseonly=False,keep=True):
    self_test()
    ref={x['case']:x for x in rows(R/'reference.csv')};p0={k:(n,f)for sc,k,n,f in sources(DEV+PRIMARY+CHECK)}
    A=[];B=[];Q=[];means=[];segments=[]
    for label in groups:
        table={}
        for k,z in ref.items():
            if z['cohort']not in sets[label]:continue
            n,f=p0[k];s=(f/'input.bin').read_bytes();assert sha(f/'input.bin')==z['sha256'] and count(s)==int(z['bits'])
            h0=count(prefix(s,1))
            table[z['title'],'Current',int(z['qp'])]=dict(z,scope=label)
            for name,path,marker in roster:
                v=R/path/k
                bare,delta=rewrite(s,f,v,n)
                blob=signal(bare,marker)
                if keep:
                    (v/'stream.bin').write_bytes(blob)
                now=count(blob);fi=count(prefix(blob,1))
                y=dict(z,scope=label,name=name,bits=now,file_bits=len(blob)*8,sha256=hashlib.sha256(blob).hexdigest(),
                       rate_kbps=now*float(z['rate_kbps'])/int(z['bits']),pct_cur=100*(now/int(z['bits'])-1),status='integer_replay')
                table[z['title'],name,int(z['qp'])]=y
                segments.append(dict(scope=label,case=k,name=name,frames=n,header_bits=now-count(bare),first_delta=fi-h0,later_delta=(now-fi)-(int(z['bits'])-h0),overall_delta=now-int(z['bits'])))
        for v in table.values():
            row=v.copy()
            for col in ('m_bits','pct_m','source'):row.pop(col,None)
            A.append(row)
        titles=sorted({x[0]for x in table});assert len(table)==4*len(titles)*(1+len(roster))
        if label=='CE32':assert len(titles)==7
        for name,_,_ in roster:
            seq=[]
            for title in titles:
                v=curve(table,title,'Current',name)
                assert v['gap']<1.e-8
                v['category']=table[title,name,22]['category']
                seq.append(v)
                for qp in [22,27,32,37]:Q.append(dict(curve(table,title,'Current',name,qp),replaced=qp))
            B+=seq
            for cat in ('C','E','CE'):
                sub=[x for x in seq if cat=='CE'or x['category']==cat]
                if not sub:continue
                m=dict(scope=label,category=cat,method=name,reference='Current',sequences=len(sub),wins=sum(x['bd_611_pct']<0 for x in sub),**{f:stat.mean(x[f]for x in sub)for f in BD})
                means.append(m)
                print(label,cat,name,m['wins'],m['sequences'],round(m['bd_611_pct'],6),flush=True)
    for k,z in [('points',A),('curves',B),('qp',Q),('means',means),('segments',segments)]:dump(R/out/(k+'.csv'),z)
    sync()




