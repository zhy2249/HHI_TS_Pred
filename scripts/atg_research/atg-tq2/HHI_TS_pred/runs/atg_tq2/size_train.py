from common import *
s=(R/'joint.cpp').read_text()
s=s.replace('constexpr int D=32;','constexpr int D=8;').replace('for(int t=0;t<7;t++)','for(int t=0;t<4;t++)')
s=s.replace('int bins=j==0?256:j==1?48:16;', '''if(j==76||(j>=82&&j<=85))continue;
      int bins=j==0?128:j==1?32:12;''')
s=s.replace('constexpr float scale=.17328679514f','constexpr float scale=.34657359028f')
s=s.replace('const int size=2048','const int size=1024')
(R/'start8.cpp').write_text(s)
