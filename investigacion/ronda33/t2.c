#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define T 78
static unsigned long long st=88172645463325252ULL; static double U(){st^=st<<13;st^=st>>7;st^=st<<17;return (st>>11)*(1.0/9007199254740992.0);}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");fseek(f,0,2);long s=ftell(f)/8;rewind(f);double*D=malloc(s*8);if(fread(D,8,s,f)!=(size_t)s)return 1;
 int N=s/(4*T+3);long k=(long)N*T;double*Co=D,*Wo=D+k,*Cr=D+2*k,*Wr=D+3*k,*MO=D+4*k,*MR=MO+N;int K0=atoi(v[2]);double PEN=atof(v[3]),be=atof(v[4]),bf=atof(v[5]);int R=atoi(v[6]),M=N-K0,H=getenv("H")?atoi(getenv("H")):252;double LB=25;
 for(int r=0;r<R;r++){double net=-49,b=0,lim=-2000,best=0,peor=0;int CM=getenv("CM")?atoi(getenv("CM")):99,mes=1,esp=0,fon=0,dias=0,gan=0,cob=0,q=0,prim=-1,ex=1,d=(int)(U()*M),np=0;
  for(int t=0;t<H;t++){if(t)d=U()<1/LB?(int)(U()*M):(d+1)%M;int g=d+K0;if(t%21==0&&t){mes=0;}if(esp){if(mes<CM){esp=0;mes++;net-=49;}else{if(t%21==20)net-=29;continue;}}double u=fon?bf:be;
   double x=MO[g]>0?fmax(1,rint(u*MO[g])):0,y=MR[g]>0?fmax(1,rint(u*MR[g])):0;double*co=Co+(long)g*T,*wo=Wo+(long)g*T,*cr=Cr+(long)g*T,*wr=Wr+(long)g*T;
   int act=(x>0&&co[T-1]!=0)||(y>0&&cr[T-1]!=0);double pl=0;int m=0;
   if(act){double obj=fmax(3000,best/.55),tope=fon?1e18:fmin(1600,fmax(obj-b,50)),col=b-lim,par=col-20*(x+y);
    if(par<=0)m=1; else {int fin=0;for(int i=0;i<T&&!fin;i++){double p=PEN*u*(i+1)/T,cu=x*co[i]+y*cr[i]-p,mi=x*wo[i]+y*wr[i]-p;
      if(mi<=-col){m=1;fin=1;}else if(mi<=-par){pl=-par;fin=1;}else if(cu>=tope){pl=cu;fin=1;}}if(!fin)pl=x*co[T-1]+y*cr[T-1]-PEN*u;}
    dias++;}
   if(!m){b+=pl;if(pl>best)best=pl;if(!(fon&&cob))lim=fmax(lim,fmin(0,b-2000));if(b-lim<150)m=1;}
   if(m){q++;ex++;fon=0;b=0;lim=-2000;best=0;dias=0;gan=0;cob=0;if(mes<CM){mes++;net-=49;}else esp=1;}
   else if(!fon){if(b>=fmax(3000,best/.55)&&dias>=2){fon=1;b=0;lim=-2000;gan=0;cob=0;net-=149;}}
   else{if(pl>=150)gan++;if(gan>=5&&b*.5>=125){double p=fmin(.5*b,2000);b-=p;net+=.9*p;cob=1;lim=0;gan=0;np++;if(prim<0)prim=t;}}
   if(t%21==20){net-=29;if(!fon&&t<H-1)net-=49;}if(net<peor)peor=net;}
  printf("%.0f %.0f %d %d %d\n",net,peor,q,prim,np);}
}
