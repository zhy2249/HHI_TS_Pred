from lower104 import *
def lower_menu(tag,name):
    lower(tag,'Price',name,'byte')
    engine=common/'E104Engine.cpp'
    src=(W/engine).read_text()
    edits=[0,0]
    def rewriteCase(match):
        body=match.group()
        for found in list(re.finditer(r'    const uint16_t (q\d+)=uint16_t\(clip\((.*)\)\);',body)):
            x=found[1];key=r'\b'+x+r'\b'
            if len(re.findall(key,body))!=1+len(re.findall(key+r'<=\d+',body)):continue
            body=body.replace(found[0],f'    const int {x}=int({found[2]});')
            edits[0]+=1
        for found in list(re.finditer(r'    const uint16_t (q\d+)=uint16_t\(bits\((trail\.age\(\d+,p\.tick\))\)\);',body)):
            x=found[1];key=r'\b'+x+r'\b'
            if len(re.findall(key,body))!=1+len(re.findall(key+r'<=\d+',body)):continue
            body=body.replace(found[0],f'    const unsigned {x}={found[2]};')
            body=re.sub(key+r'<=(\d+)',lambda h:x+'<'+str(1<<int(h[1]))+'u',body)
            edits[1]+=1
        return body
    src=re.sub(r'  case \d+: \{\n[\s\S]*?\n  \}',rewriteCase,src)
    # Lower a field where it is consumed, so no common Point construction is required.
    obs=(W/dest/'Observation.h').read_text()
    mapping=dict(re.findall(r'z\.(\w+)=([^;]+);',obs))
    mapping['qp']='a.qp'
    def one(m):
        x=m[1]
        value=re.sub(r'\ba\.',r'this->a.',mapping[x]).replace('uint8_t(e.','uint8_t(evidence.').replace('p.spectra','spectra').replace('m.get','prob.get').replace('u.first','prob.getState().first').replace('u.second','prob.getState().second')
        return '('+value+')'
    src=src.replace('  const Point a=point(*this,ctx,prob,raw);\n','')
    src=re.sub(r'(?<!->)\ba\.(\w+)',one,src)
    assert not re.search(r'\be\.(hx|hy|axis|mx|my|rev)',src)
    i=src.index('unsigned State::request(');j=src.index('\n}',i)
    inline=src[i:j+2].replace('unsigned State::request','unsigned request').replace('\n','\n  ')
    st=(W/dest/'State.h').read_text()
    st=st.replace('unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);',inline)
    assert 'blocked='in st
    put(engine,src[:i]+src[j+2:]);put(dest/'State.h',st)
    v=R/tag/'version.json';meta=json.loads(v.read_text());meta.update(design='M',rewritten=edits)
    write(v,json.dumps(meta,indent=1));sync()
if __name__=='__main__':
    for _ in range(400):
        if (R/'L4/decoded.csv').exists():break
        time.sleep(3)
    assert (R/'L4/decoded.csv').exists()
    for arg in sys.argv[1:]:
        tag,name=arg.split('/')
        if (R/tag/'decoded.csv').is_file():continue
        lower_menu(tag,name);build(tag)



