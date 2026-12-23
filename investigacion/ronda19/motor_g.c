// ronda 18: familias A (rango), B (ruido), C (hora). uso: g dias.bin cfg.bin fam salida.bin
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{int n;int m[80];double o[80],h[80],l[80],c[80],vw[80];double pc,ret1;double sg[6][80];}Dia;
static double U=2;
static int LB[6]={5,10,14,20,30,60};
typedef struct{double tgt;double be,esc;}Reg;
static inline double nivel(int s,double e,double stop,int hs,const Reg*r,double mx){ // nivel de salida vigente; NAN si no hay
  double f=NAN; if(r->be>0&&mx>=r->be)f=e; if(r->esc>0&&mx>=r->esc)f=e+s*(floor(mx/100)*100-100)/U;
  if(hs&&!isnan(f))return s>0?fmax(stop,f):fmin(stop,f); return hs?stop:f;}
// recorre puntos; devuelve 1 si sale
static int tramo(int s,double e,double*mx,double stop,int hs,const Reg*r,const double*p,int np,double*x){
  double p0=p[0];
  for(int i=0;i<np;i++){double q=p[i];
    if(s*(q-p0)<0||i==0){double st=nivel(s,e,stop,hs,r,*mx); if(!isnan(st)&&s*(q-st)<=0){*x=i==0?q:(s*(p0-st)>0?st:p0);return 1;}}
    if(r->tgt>0&&s*(q-(e+s*r->tgt))>=0){double T=e+s*r->tgt;*x=(i==0)?q:T;return 1;}
    double g=s*(q-e)*U; if(g>*mx)*mx=g; p0=q;}
  return 0;}
static inline void pts(const Dia*d,int j,double*p){int up=d->c[j]>=d->o[j];p[0]=d->o[j];p[1]=up?d->l[j]:d->h[j];p[2]=up?d->h[j]:d->l[j];p[3]=d->c[j];}
static int lado(int f,const Dia*d,int s){ if(f==1)return d->ret1>=-0.01; if(f==2)return s==(d->ret1>=0?1:-1); if(f==3)return s==(d->o[0]>=d->pc?1:-1); return 1;}
static int ult(const Dia*d,int fin){int u=-1;for(int i=0;i<d->n;i++)if(d->m[i]<=fin-5)u=i;return u;}
// A: dur,modo(0 ambas 1 compra 2 venta 3 contra),frac,be,tgtR,fin,ultent,sac,filtro
static double A(const Dia*d,const double*k,int fed){
  if(fed)return 0; int F=570+(int)k[0],mo=k[1],fi=k[8];double hi=-1e9,lo=1e9;int i0=-1;
  for(int i=0;i<d->n;i++){if(d->m[i]<F){hi=fmax(hi,d->h[i]);lo=fmin(lo,d->l[i]);}else if(i0<0)i0=i;}
  int u=ult(d,(int)k[5]); if(i0<0||hi<0)return 0; double w=hi-lo; if(w<=0)return 0;
  int cu=1,cd=1; if(mo==1)cd=0; if(mo==2)cu=0; int sg=mo==3?-1:1; if(!lado(fi,d,sg))cu=0; if(!lado(fi,d,-sg))cd=0;
  for(int i=i0;i<=u;i++){ if(d->m[i]>=k[6])break; int up=cu&&d->h[i]>hi,dn=cd&&d->l[i]<lo; if(!up&&!dn)continue; double P[4];pts(d,i,P);int b;
    if(up&&dn)b=((P[1]>P[0]||d->o[i]>hi)&&!(d->o[i]<lo))?1:-1; else b=up?1:-1;
    double e=b>0?fmax(hi,d->o[i]):fmin(lo,d->o[i]); int s=b*sg; double st=(k[2]==1&&sg==1)?(b>0?lo:hi):e-s*k[2]*w; double risk=fabs(e-st); Reg r={k[4]*risk,k[3],0};
    int cz=3;for(int q=0;q<4;q++)if(b*(P[q]-e)>=0){cz=q;break;} double R[5]={e};int nr=1;for(int q=cz;q<4;q++)R[nr++]=P[q]; double mx=0,x;
    if(tramo(s,e,&mx,st,1,&r,R,nr,&x))return s*(x-e)*U-10;
    if(k[7]>0&&i>0&&s*(d->c[i]/d->c[i-1]-1)<-k[7])return s*(d->c[i]-e)*U-10;
    for(int j=i+1;j<=u;j++){pts(d,j,P); if(tramo(s,e,&mx,st,1,&r,P,4,&x))return s*(x-e)*U-10; if(k[7]>0&&s*(d->c[j]/d->c[j-1]-1)<-k[7])return s*(d->c[j]-e)*U-10;}
    return s*(d->c[u]-e)*U-10;}
  return 0;}
// B: mult,frec,lb(idx),modo,vwap,esc,emerg,inicio,ultent,filtro
static double B(const Dia*d,const double*k){
  int fr=k[1],L=k[2],mo=k[3],vw=k[4],fi=k[9],u=ult(d,955);double base=fmax(d->o[0],d->pc),bas2=fmin(d->o[0],d->pc),pl=0,e=0,mx=0,x;int s=0,ie=0;Reg r={0,0,k[5]};
  for(int i=0;i<=u;i++){
    if(s&&i>ie){double P[4];pts(d,i,P); if(tramo(s,e,&mx,e*(1-s*k[6]),k[6]>0,&r,P,4,&x)){pl+=s*(x-e)*U-11;s=0;}}
    int t=d->m[i]+5; if(i==u)break; if(t<600||t%fr)continue;
    double ub=base*(1+d->sg[L][i]*k[0]),lb=bas2*(1-d->sg[L][i]*k[0]);int nv=d->c[i]>ub?1:d->c[i]<lb?-1:0;
    int en=nv; if(mo==3)en=-nv; if(en>0&&mo==2)en=0; if(en<0&&mo==1)en=0; if(en&&!lado(fi,d,en))en=0; if(t<k[7]||t>k[8])en=0;
    if(s){int sal; if(mo==3)sal=vw?(s>0?d->c[i]>=d->vw[i]:d->c[i]<=d->vw[i]):nv==0; else sal=s>0?d->c[i]<(vw?fmax(ub,d->vw[i]):ub):d->c[i]>(vw?fmin(lb,d->vw[i]):lb);
      if(sal&&en!=s){pl+=s*(d->c[i]-e)*U-11;s=0;}}
    if(!s&&en){s=en;e=d->c[i];ie=i;mx=0;}
  }
  if(s)pl+=s*(d->c[u]-e)*U-11; return pl;}
// C: T1,T2,umbral,modo(1 sigue,-1 contra),dir,filtro
static double C(const Dia*d,const double*k){int a=-1;for(int i=0;i<d->n;i++)if(d->m[i]+5<=k[0])a=i;int u=ult(d,(int)k[1]);if(a<0||u<=a)return 0;double r0=d->c[a]/d->o[0]-1;
  if(fabs(r0)<k[2]*d->sg[2][a]||r0==0)return 0;int s=(r0>0?1:-1)*(int)k[3];if(k[4]==1&&s<0)return 0;if(k[4]==2&&s>0)return 0;if(!lado((int)k[5],d,s))return 0;double e=d->c[a],mx=0,x;Reg r={0,0,0};
  for(int j=a+1;j<=u;j++){double P[4];pts(d,j,P);if(tramo(s,e,&mx,e*(1-s*.01),1,&r,P,4,&x))return s*(x-e)*U-11;}return s*(d->c[u]-e)*U-11;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int nd;fread(&nd,4,1,f);Dia*D=calloc(nd,sizeof(Dia));int*fed=malloc(4*nd);static double ab[400000][80];
  for(int i=0;i<nd;i++){Dia*d=D+i;double b[80*6];fread(&d->n,4,1,f);fread(fed+i,4,1,f);fread(b,8,6*d->n,f);double a=0,w=0;
    for(int j=0;j<d->n;j++){double*q=b+6*j;d->m[j]=q[0];d->o[j]=q[1];d->h[j]=q[2];d->l[j]=q[3];d->c[j]=q[4];a+=(q[2]+q[3]+q[4])/3*q[5];w+=q[5];d->vw[j]=a/fmax(w,1);}
    for(int j=0;j<80;j++){int z=j<d->n?j:d->n-1;ab[i][j]=fabs(d->c[z]/d->o[0]-1);}
    if(i)d->pc=D[i-1].c[D[i-1].n-1]; if(i>1)d->ret1=D[i-1].c[D[i-1].n-1]/D[i-2].c[D[i-2].n-1]-1;
    for(int L=0;L<6;L++)if(i>=LB[L])for(int j=0;j<80;j++){double t=0;for(int q=1;q<=LB[L];q++)t+=ab[i-q][j];d->sg[L][j]=t/LB[L];}}
  fclose(f);int fam=v[3][0],w=fam=='A'?9:fam=='B'?10:6;f=fopen(v[2],"rb");fseek(f,0,SEEK_END);long N=ftell(f)/8/w;rewind(f);double*K=malloc(N*w*8);fread(K,8,N*w,f);fclose(f);
  f=fopen(v[4],"wb");float*o=malloc(4*nd);for(long i=0;i<N;i++){for(int t=0;t<nd;t++)o[t]=t<60?0:(U=50000/D[t].pc,0)?0:fam=='A'?A(D+t,K+i*w,fed[t]):fam=='B'?B(D+t,K+i*w):C(D+t,K+i*w);fwrite(o,4,nd,f);}fclose(f);return 0;}
