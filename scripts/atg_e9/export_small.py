from restricted import *
import struct
def export(model):
    binary=bytearray()
    for k in names:
        cols=selected(names.index(k))
        m=lgb.Booster(model_file=str(r/model/(k+'.txt')))
        forest=m.dump_model()['tree_info']
        binary+=struct.pack('<i',len(forest))
        for tree in forest:
            data=[]
            def insert(v):
                i=len(data);data.append(None)
                if 'leaf_value'in v:
                    data[i]=(65535,0,0,0,round(v['leaf_value']*8192))
                else:
                    assert v['decision_type']=='<='
                    threshold=int(np.floor(v['threshold']))
                    assert 0<=threshold<=65535
                    l=insert(v['left_child']);q=insert(v['right_child'])
                    data[i]=(cols[v['split_feature']],l,q,threshold,0)
                return i
            insert(tree['tree_structure'])
            binary+=struct.pack('<i',len(data))
            for a,l,h,v,diff in data:binary+=struct.pack('<HBBHh',a,l,h,v,diff)
    (r/(model+'.bin')).write_bytes(binary)
    print(model,len(binary),sha(r/(model+'.bin')))
if __name__=='__main__':export(sys.argv[1])
