import sys; sys.path.insert(0,'/home/claude/r13')
import base as BB, struct,subprocess,math,re,numpy as np,pandas as pd
src=open('run.py').read(); cab=src.split("D=[d for d in dias")[0]; exec(cab)
AP={'spx':('America/New_York','09:30'),'dax':('Europe/Berlin','09:00'),'cac':('Europe/Paris','09:00'),'ftse':('Europe/London','08:00'),'nikkei':('Asia/Tokyo','09:00')}
b=[30,0,1,150,0,955,955,.006,0]; q=[1,30,2,0,1,200,.01,600,950,0]; np.array([b],float).tofile('w_A.cfg'); np.array([q],float).tofile('w_B.cfg')
Zs=[];DD={}
for mk,(tz,ap) in AP.items():
    x=BB.barras(mk).tz_convert(tz); h,mi=map(int,ap.split(':')); s=x.index.hour*60+x.index.minute-(h*60+mi); x=x[(s>=0)&(s<390)&(x.index.dayofweek<5)]; x=x.assign(m=570+((x.index.hour*60+x.index.minute-(h*60+mi))//5)*5)
    D=[]
    for d,g in x.groupby(x.index.date):
        if len(g)>=70 and g.m.iloc[0]==570: D.append((pd.Timestamp(d),g.m.values,g.open.values,g.high.values,g.low.values,g.close.values,np.ones(len(g))))
    with open('w.bin','wb') as f:
        f.write(struct.pack('i',len(D)))
        for d,m,o,h_,l,c,v in D: n=min(len(m),80); f.write(struct.pack('ii',n,int(mk=='spx' and d in F))); f.write(np.column_stack([m,o,h_,l,c,v])[:n].astype('f8').tobytes())
    L=[]
    for n in 'AB': subprocess.run(['./g','w.bin',f'w_{n}.cfg',n,f'w_{n}.f4'],check=True); L.append(np.fromfile(f'w_{n}.f4','f4').astype(float))
    fd=pd.DatetimeIndex([d[0] for d in D]); N=len(fd); P=pd.DataFrame([(o[0],h_.max(),l.min(),c[-1]) for _,m,o,h_,l,c,v in D],columns=list('ohlc'),index=fd); pc=P.c.shift(); rg=(P.h-P.l)/P.o*100; v14=rg.rolling(14).mean()
    Z=pd.DataFrame({'vol':np.log(v14),'volrel':np.log(v14/v14.rolling(250,min_periods=100).median()),'r20':P.c.pct_change(20),'ma200':P.c/P.c.rolling(200,min_periods=100).mean()-1,'limpieza':((P.c-P.o).abs()/(P.h-P.l)).rolling(20).mean(),'hueco':(P.o/pc-1).abs().rolling(20).mean(),'r1':P.c.pct_change()}).shift()
    G=((Z-Z.expanding(min_periods=100).mean())/Z.expanding(min_periods=100).std()).clip(-3,3).values
    E=max(np.where(fd>='2013-01-01')[0][0],400); Q=np.ones((N,2))
    for t in range(E,N):
        H=np.arange(130,t); d=((G[H]-G[t])**2).sum(1); I=H[np.argsort(d)[:250]]
        for j in (0,1): y=L[j][I]; s=y.mean()/(y.std()+1e-9)*250**.5; Q[t,j]=0 if s<0 else 1 if s<1 else 1.5
    f=L[0]+L[1]; W=np.arange(E,N); u=lambda q:pd.Series(q).rolling(250,min_periods=100).std().shift().values; uf=u(f)
    def dif(Q): z=Q[:,0]*L[0]+Q[:,1]*L[1]; return (z*np.clip(np.nan_to_num(uf/u(z),nan=1,posinf=3),.3,3)-f)[W]
    d=dif(Q); rng=np.random.default_rng(3); pl=[]
    for kk in range(60,len(W)-60): Q2=Q.copy(); Q2[W]=np.roll(Q[W],kk,axis=0); pl.append(dif(Q2).mean())
    pl=np.array(pl); z=(d.mean()-pl.mean())/pl.std(); Zs.append(z); t=lambda x:x.mean()/x.std()*len(x)**.5
    DD[mk]=pd.Series(d-pl.mean(),fd[W]);print(f'{mk:7s} días {len(W)} fijo ${f[W].mean():+6.1f} (t {t(f[W]):+.1f}) | con contexto dif {d.mean():+5.1f} (t {t(d):+.1f}) | azar {pl.mean():+5.1f} ± {pl.std():.1f} | z {z:+.2f} | percentil {np.mean(pl<d.mean()):.0%}')
Zs=np.array(Zs); print('z > 0 en',(Zs>0).sum(),'de 5 · Stouffer',round(Zs.sum()/5**.5,4))

C=pd.DataFrame(DD); r=C.corr(); print('correlación media entre mercados',round((r.values.sum()-5)/20,3)); print('Stouffer corregido por correlación',round(Zs.sum()/r.values.sum()**.5,3)); m=C.mean(axis=1); print('promedio de los 5: t',round(m.mean()/m.std()*len(m)**.5,2),'| 2013-18',round(m[:'2018'].mean(),1),'2019-22',round(m['2019':'2022'].mean(),1),'2023-26',round(m['2023':].mean(),1))
