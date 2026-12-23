#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define T 78
static double *Co,*Wo,*Cr,*Wr,*MO,*MR,*PX; static int N;
static unsigned long long st; static double U(){st^=st<<13;st^=st>>7;st^=st<<17;return (st>>11)*(1.0/9007199254740992.0);}
typedef struct{int et,n,k,pausa,ini,reemb,ven,ncob,viva;double b,m,sp,gan;}A;
static double PEN,SZ[4],BUF;static double*DZ=0;static int CIC;static double TOPE=2e6;
static void nueva(A*a){memset(a,0,sizeof*a);a->et=1;a->m=1;a->sp=.8;a->viva=1;}
/* devuelve 1 si quema; *pago */
static int dia(A*a,int d,double*pago,double tot){*pago=0;if(a->pausa){a->pausa--;return 0;}
 double C0=1e5*(a->et==3?a->m:1),mm=a->et==3?a->m:1,mf=a->et==1?.10*C0:.05*C0;int listo=a->et<3&&a->b>=mf;double meta=(a->et<3&&!listo)?fmax(mf-a->b,100):1e18;
 double no,nr,ba,mx=floor(.85*C0*15/(2*PX[d]));
 if(listo){no=MO[d]>0;nr=MR[d]>0;ba=(no+nr)/2;}else{ba=((a->ini&&a->et==1)?6:(DZ?DZ[d]:SZ[a->et]))*mm;no=MO[d]>0?fmax(1,rint(ba*MO[d])):0;nr=MR[d]>0?fmin(fmax(1,rint(ba*MR[d])),fmax(mx-no,0)):0;}
 const double*co=Co+d*T,*wo=Wo+d*T,*cr=Cr+d*T,*wr=Wr+d*T;int hay=(no>0&&co[T-1]!=0)||(nr>0&&cr[T-1]!=0);
 double piso=-.10*C0,room=fmin(.05*C0,a->b-piso),m=no+nr,fr=room-fmax(.004*C0,60*m),r=0;int q=0,op=0;
 if(hay&&fr>0){op=1;for(int t=0;t<T;t++){double z=PEN*ba*(t+1)/T,c=no*co[t]+nr*cr[t]-z,w=no*wo[t]+nr*wr[t]-z;r=c;if(w<=-room){r=-room;q=1;break;}if(w<=-fr){r=fmax(-fr-4*m,-room);break;}if(c>=meta){break;}}}
 double ag=a->et<3?.02:.008;if(q||a->b+r-piso<ag*C0)return 1;a->b+=r;a->n+=op;
 if(a->et<3){if(a->b>=mf&&a->n>=4){a->et++;a->b=0;a->n=0;a->pausa=a->et==2?2:5;a->k=0;}return 0;}
 a->k++;a->ven++;a->gan+=r;double bf=BUF*C0;
 if(a->k>=CIC&&a->b-bf>100){double x=a->b-bf;*pago=a->sp*x+(a->reemb?0:590);a->reemb=1;a->b-=x;a->k=0;a->ncob++;}
 if(a->ven>=84&&a->gan>=.10*C0&&a->ncob>=2&&a->b>=0){if(tot+25000<=TOPE){a->m+=.25;a->sp=.9;}a->ven=0;a->gan=0;a->ncob=0;}
 return 0;}

/* uso: p bin K0 PEN S NM t1 t2 t3 BUF theta kappa rutas ; env: G (factor 5 años) LB SEED BAL K1 */
int main(int c,char**v){FILE*f=fopen(v[1],"rb");fseek(f,0,2);long s=ftell(f)/8;rewind(f);double*D=malloc(s*8);if(fread(D,8,s,f)!=(size_t)s)return 1;N=s/(4*T+3);long k=(long)N*T;Co=D;Wo=D+k;Cr=D+2*k;Wr=D+3*k;MO=D+4*k;MR=MO+N;PX=MR+N;
 int K0=atoi(v[2]);PEN=atof(v[3]);double S=atof(v[4]);int NM=atoi(v[5]);SZ[1]=atof(v[6]);SZ[2]=atof(v[7]);SZ[3]=atof(v[8]);BUF=atof(v[9]);double TH=atof(v[10]),KA=atof(v[11]);int R=atoi(v[12]);CIC=21;
 double PA[4]={BUF,SZ[1],SZ[2],SZ[3]},PO[4]={BUF,SZ[1],SZ[2],SZ[3]};if(c>16){PO[1]=atof(v[13]);PO[2]=atof(v[14]);PO[3]=atof(v[15]);PO[0]=atof(v[16]);}double G=getenv("G")?atof(getenv("G")):1.716,LB=getenv("LB")?atof(getenv("LB")):25,BAL=getenv("BAL")?atof(getenv("BAL")):3314.52,CAP=getenv("CAP")?atof(getenv("CAP")):1e4;int M=N-K0,H=getenv("HY")?252*atoi(getenv("HY")):1260,SINI=getenv("SINI")!=0,SEQ=getenv("SEQ")!=0,NX=getenv("NX")?atoi(getenv("NX")):4;double HZ=getenv("HZ")?atof(getenv("HZ")):0,PR=getenv("PR")?atof(getenv("PR")):590;
 TOPE=2e6*fmax(1,NX/4.);st=88172645463325252ULL+(getenv("SEED")?atoi(getenv("SEED")):0)*7919ULL;for(int i=0;i<200;i++)U();double g=pow(G,1.0/H);
 for(int r=0;r<R;r++){A a[16];int na=0,comp=0,quem=0,tb=-1,prim=-1;if(!SINI){nueva(&a[0]);a[0].ini=1;a[0].b=BAL;a[0].n=13;na=1;}double W=CAP,q=1,lock=-S,ex[16],minx=0;int cerr=0,fin=0,d=SEQ?3*r%(M-H):(int)(U()*M);
  for(int t=0;t<H;t++){double*Q=cerr?PO:PA;SZ[1]=Q[1];SZ[2]=Q[2];SZ[3]=Q[3];BUF=Q[0];if(t)d=SEQ?d+1:U()<1/LB?(int)(U()*M):(d+1)%M;q*=g;W*=g;if(HZ>0&&!fin&&U()<HZ/252){fin=1;na=0;}double pg=0,tot=0;for(int i=0;i<na;i++)tot+=1e5*(a[i].et==3?a[i].m:1);
   for(int i=0;i<na;){double p;int z=dia(&a[i],d+K0,&p,tot);pg+=p;if(p>0&&prim<0)prim=t;if(z){a[i]=a[--na];quem++;}else i++;}
   W+=.75*.99*pg;if(t>=100&&na)W-=17/21.;double e=W/q-CAP;if(e>=TH)cerr=1;if(cerr&&e>0)lock=fmax(lock,KA*e);
   int nm=cerr?NX:NM;while(!fin&&na<nm&&(W-PR)/q-CAP>=lock){W-=PR;comp++;nueva(&a[na++]);}
   e=W/q-CAP;if(e<minx)minx=e;if(e>=0&&tb<0&&prim>=0)tb=t;if(t%252==251)ex[t/252]=e;}
  printf("%.0f %.0f %.0f %.0f %.0f %.0f %.0f %d %d %d %d\n",W,ex[0],ex[1],ex[2],ex[3],ex[4],minx,comp,quem,prim,cerr);}
}
