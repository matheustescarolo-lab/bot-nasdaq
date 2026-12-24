// Copia reducida de b34.c (ronda 30): solo FTMO, sin D4. Saldo y días de la cuenta actual por variable.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define T 78
typedef struct{double *Co,*Wo,*Cr,*Wr,*MO,*MR,*PX;int N;}Esc;
typedef struct{int et,n,k,pausa,ini,reemb,ven,ncob,n4;double b,m,sp,gan,cic;}A;
static double PR=576,NOT=.9;static int CYC=21;
static uint64_t s1,s2;static double U(uint64_t*s){*s^=*s<<13;*s^=*s>>7;*s^=*s<<17;return(*s>>11)*(1.0/9007199254740992.0);}
static uint64_t mez(uint64_t x){x+=0x9E3779B97F4A7C15ULL;x=(x^(x>>30))*0xBF58476D1CE4E5B9ULL;x=(x^(x>>27))*0x94D049BB133111EBULL;return x^(x>>31);}
static void nueva(A*a){memset(a,0,sizeof*a);a->et=1;a->m=1;a->sp=.8;}
static double isr(double u){double m=u*19.97;static double L[]={0,10135.11,86022.11,151176.19,175735.66,210403.69,424353.97,668840.14,1276925.98,1702567.97,5107703.92},G[]={0,194.59,5051.37,12140.13,16069.64,22282.14,67981.9,125485.07,307910.81,444116.23,1601862.46},P[]={.0192,.064,.1088,.16,.1792,.2136,.2352,.30,.32,.34,.35};if(m<=0)return 0;int i=10;while(i>0&&m<=L[i])i--;return(G[i]+P[i]*(m-L[i]))/19.97;}
static int dia(A*a,const Esc*E,int d,double PEN,double z1,double z3,double tot,int prime,double*pago){*pago=0;if(a->pausa){a->pausa--;return 0;}
 int fo=a->et==3;double mm=fo?a->m:1,C0=1e5*mm,mf=(a->et==1?.10:.05)*C0,meta=1e18;int listo=0;if(!fo){if(a->b>=mf)listo=1;else meta=fmax(mf-a->b,100);}
 double mxm=floor(.85*C0*15/(2*E->PX[d])),no,nr,ba,MO=E->MO[d],MR=E->MR[d];
 if(listo){no=MO>0?1:0;nr=MR>0?1:0;ba=(no+nr)/2;}else{ba=(fo?z3:(a->ini&&a->et==1)?6:z1)*mm;no=MO>0?fmax(1,rint(ba*MO)):0;nr=MR>0?fmin(fmax(1,rint(ba*MR)),fmax(mxm-no,0)):0;}
 long o=(long)d*T;const double*co=E->Co+o,*wo=E->Wo+o,*cr=E->Cr+o,*wr=E->Wr+o;int hay=(no>0&&co[T-1]!=0)||(nr>0&&cr[T-1]!=0);
 double piso=-.10*C0,room=fmin(.05*C0,a->b-piso),m=no+nr,fr=room-fmax(.004*C0,60*m),r=0,pen=(PEN+(fo?NOT:0))*ba;int q=0,op=0;
 if(hay&&fr>0){op=1;r=no*co[T-1]+nr*cr[T-1]-pen;for(int t=0;t<T;t++){double z=pen*(t+1)/T,c=no*co[t]+nr*cr[t]-z,w=no*wo[t]+nr*wr[t]-z;if(w<=-room){r=-room;q=1;break;}if(w<=-fr){r=fmax(-fr-4*m,-room);break;}if(c>=meta){r=c;break;}}}
 double ag=fo?.008:.02;if(q||a->b+r-piso<ag*C0)return 1+fo;a->b+=r;a->n+=op;
 if(!fo){if(a->b>=mf&&a->n>=4){a->et++;a->b=0;a->n=0;a->pausa=a->et==2?2:5;a->k=0;}return 0;}
 a->k++;a->ven++;a->gan+=r;a->cic+=r;
 if(a->k>=CYC&&a->b>100){double sp=prime?.9:a->sp,x=a->b;*pago=sp*x+(a->reemb?0:PR);a->reemb=1;a->b-=x;a->k=0;a->ncob++;if(a->cic>=.04*C0)a->n4++;a->cic=0;}
 if(a->ven>=84&&a->gan>=.10*C0&&a->ncob>=2&&a->b>=0){if(tot+25000<=2e6){a->m+=.25;a->sp=.9;}a->ven=0;a->gan=0;a->ncob=0;}
 return 0;}
static Esc lee(const char*n,int k0){Esc e;FILE*f=fopen(n,"rb");fseek(f,0,2);long s=ftell(f)/8;rewind(f);double*D=malloc(s*8);if(fread(D,8,s,f)!=(size_t)s)exit(1);fclose(f);int N=s/(4*T+3);long k=(long)N*T;e.Co=D+(long)k0*T;e.Wo=D+k+(long)k0*T;e.Cr=D+2*k+(long)k0*T;e.Wr=D+3*k+(long)k0*T;e.MO=D+4*k+k0;e.MR=D+4*k+N+k0;e.PX=D+4*k+2*N+k0;e.N=N-k0;return e;}
static double env(const char*n,double d){char*s=getenv(n);return s?atof(s):d;}
int main(int c,char**v){int R=atoi(v[1]);uint64_t SEED=atoi(v[2]);Esc E=lee(getenv("BIN"),env("K0",0));PR=env("PRECIO",576);NOT=env("NOT",.9);double MU=env("MU",28),SD=env("SD",25),B0=env("B0",3314.52),HZ=env("HZ",.1),W0=env("W0",1e4),uni=20000,res=20000,z1=6,z3=3,LB=25;int N0=env("ND",13),H=1260;
 double MED=0;int ac=0,M=E.N;for(int i=0;i<M;i++){double a=E.MO[i]*E.Co[(long)i*T+T-1],b=E.MR[i]*E.Cr[(long)i*T+T-1];MED+=(a+b)/M;ac+=(E.MO[i]>0&&E.Co[(long)i*T+T-1]!=0)||(E.MR[i]>0&&E.Cr[(long)i*T+T-1]!=0);}double ACT=ac/(double)M;fprintf(stderr,"bruto %.2f activo %.4f dias %d\n",MED,ACT,M);
 for(int r=0;r<R;r++){s1=mez(SEED*1000003ULL+r*2+1);s2=mez(SEED*7000003ULL+r*2+7777);A a[24];int pf=0,pf2=0,pc=0;int na=1,prim=-1,p3=0,ult=-9999,prime=0,bloq=0,gratis=0,u=0,comp=0,quem=0,fon=-1,f1=-1;nueva(&a[0]);a[0].ini=1;a[0].b=B0;a[0].n=N0;
  double u1=U(&s2),u2=U(&s2),pen=(MED-(MU+SD*sqrt(-2*log(u1+1e-12))*cos(6.283185307*u2)))/ACT,C=W0,O=0,cum=0,ret=0,yc=0,yr=0,ys=0,yp=0,t2=-1,t3=-1,mn=W0;int d=(int)(U(&s1)*M);
  for(int t=0;t<H;t++){if(t)d=U(&s1)<1/LB?(int)(U(&s1)*M):(d+1)%M;if(HZ>0){if(bloq>0)bloq--;if(U(&s2)<HZ/252){na=0;bloq=63;prime=0;}}
   double pg=0,tot=0;for(int i=0;i<na;i++)tot+=1e5*(a[i].et==3?a[i].m:1);
   for(int i=0;i<na;){double x;int z=dia(&a[i],&E,d,pen,z1,z3,tot,prime,&x);pg+=x;if(z){if(z==2)ult=t;quem++;a[i]=a[--na];}else{if(!prime&&a[i].n4>=4&&t-ult>=84){prime=1;gratis++;}if(a[i].et==2&&f1<0)f1=t;if(a[i].et==3&&fon<0)fon=t;i++;}}
   for(int i=0;i<na;i++)if(a[i].ini){if(a[i].et>=2)pf=1;if(a[i].et==3)pf2=1;if(a[i].reemb)pc=1;}if(t==1259)fprintf(stderr,"I %d %d %d\n",pf,pf2,pc);if(pg>0&&prim<0)prim=t;pg*=.99;cum+=pg;yc+=pg;C+=.75*pg;ret+=.25*pg;if(t>=100&&(na||u)){double x=17./21*(1+(na-1)/5);C-=x;ys+=x;}
   if(t%21==0)u=(p3&&O>0)?(int)(O/uni):0;if(u>0){double x=rint(u*E.MO[d])*E.Co[(long)d*T+T-1]+rint(u*E.MR[d])*E.Cr[(long)d*T+T-1];if(x!=0){x-=pen*u;O+=x;yp+=x;}}
   if(t2<0&&cum>=1e4)t2=t;if(t3<0&&O>=uni)t3=t;if(!p3&&prim>=0&&t-prim>=126&&cum>=2e4)p3=1;
   int cap=prim>=0?(prime?6:4):1;while(!bloq&&na<cap){double pr=gratis>0?0:PR;if(C<pr&&O>0){double x=fmin(pr-C,O);O-=x;C+=x;}if(C<pr)break;if(pr==0)gratis--;C-=pr;yr+=pr;comp++;nueva(&a[na++]);}
   if(p3&&t%21==0){if(C>res){O+=C-res;C=res;}else if(C<res*.25&&O>0){double x=fmin(res*.25-C,O);O-=x;C+=x;}}
   if(C+O<mn)mn=C+O;
   if(t%252==251){double inc=yc-yr-ys+yp,tx=isr(inc);C-=tx-ret;ret=0;if(C<0&&O>0){double x=fmin(-C,O);C+=x;O-=x;}if(C<0)C=0;
    printf("%d %d %.0f %.0f %.0f %.0f %.0f %.0f %.0f %d %.1f %.1f %.1f %.1f %.1f %d %d %.0f\n",r,t/252,inc,yc,yr,ys,yp,tx,C+O,na,f1<0?-1.:f1/21.,fon<0?-1.:fon/21.,prim<0?-1.:prim/21.,t2<0?-1.:t2/21,t3<0?-1.:t3/21,comp,quem,mn);yc=yr=ys=yp=0;comp=quem=0;}
  }}
}
