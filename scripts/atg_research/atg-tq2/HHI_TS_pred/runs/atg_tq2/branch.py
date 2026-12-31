from common import *
def make():
    text=(R/'replay.cpp').read_text()
    text=text.replace('Book book;book.load(model,atoi(argv[6]));','''Bank joint,bare;
 joint.load(model+"/0_"+string(argv[6])+".tq");
 bare.load(model+"/1_"+string(argv[6])+".tq");''')
    text=text.replace('int d=0;if(g>=0)d=book.b[g].score(describe(a,b,sp,p,g));','''int d=0,small=0;
       if(g>=0){
          auto x=describe(a,b,sp,p,g);x[86]=g;
          if(g==1)x[1]=511-x[1];
          auto sign=g==1?-1:1;
          d=sign*joint.score(x);
          small=sign*bare.score(x);
       }''')
    text=text.replace('struct Check{unsigned tag,raw;int truth,group,score;};','struct Check{unsigned tag,raw;int truth,group,score;int small=0;};').replace('int(a.truth),g,d});','int(a.truth),g,d,small});')
    text=text.replace('Book::row(a.r,d)','Book::row(a.r,masks[k]==255?small:d)').replace('?a.score:0','?(masks[k]==255?a.small:a.score):0')
    (R/'joint_replay.cpp').write_text(text)
if __name__=='__main__':make()
