// A bounded online prediction state in units of the common pre-map score.
struct Drift{
  int bias[20]{},slope[20]{},poles[40]{};
  static int sign(int x){return (x>0)-(x<0);}
  static int step(int x){return (x+16384)>>15;}
  static int leak(int a,int b){return a+b-(a>>12);}
  int ask(int g,int d,int r,int mode)const{
     int s=d;
     switch(mode){
       case 1:s+=step(bias[g]);break;
       case 2:s+=step(poles[2*g+(r>=256)]);break;
       case 3:s+=step(bias[g]+sign(d)*slope[g]);break;
       case 4:s+=step(poles[2*g+(d>0)]);break;
       case 5:s+=step(bias[g]+((r>=256)?slope[g]:-slope[g]));break;
       case 6:s+=step(bias[g]+(slope[g]*std::clamp(d,-12,12)>>3));break;
     }
     return s;
  }
  void advance(int g,int d,int r,int q,int y,int mode){
     int e=1024*y-int(2*q)-1;
     bias[g]=leak(bias[g],e);
     int i=2*g+(mode==2?r>=256:d>0);
     poles[i]=leak(poles[i],e);
     int factor=mode==3?8*sign(d):mode==5?(r>=256?8:-8):std::clamp(d,-12,12);
     slope[g]=leak(slope[g],(factor*e)>>3);
  }
};
