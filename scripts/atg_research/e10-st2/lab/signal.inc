def signal(data,version):
 out=bytearray();n=0
 for pre,u in nal(data):
    if typ(u)==17:
        n+=1;head=u[:1+(u[0]&1)]
        raw=u[len(head):].replace(b'\0\0\3',b'\0\0');x=int.from_bytes(raw,'big')
        k=(x&-x).bit_length()-1
        assert 0<=k<8 and not ((x>>(k+1))&1)
        x=(((x>>(k+2))<<25)|(1<<24)|(1<<16)|version)*2+1
        u=head+escape((x<<k).to_bytes(len(raw)+3,'big'))
    out+=pre+u
 assert n>=1
 return bytes(out)
