import io,contextlib
src=open('run.py').read(); src=src.split("Dc={m:np.ones")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
a=T[[d[0] for d in T].index(pd.Timestamp('2026-11-17'))]; print('empalme 17-nov cierre: Dukascopy',P.c['2026-11-17'],'Tickmill',a[5][-1]); print(P.tail(6).round(0).assign(hueco=((P.o/pc-1)*100).round(2),dia=(P.c.pct_change()*100).round(2)).to_string())
fijo=X[0][0]+X[1][0]; fin=np.where(fd<='2026-11-17')[0][-1]; W=np.arange(E,fin+1); Y=fd[W].year.values; t_=lambda x:x.mean()/x.std(ddof=1)*math.sqrt(len(x)); sh=lambda x:x.mean()/x.std()*math.sqrt(252)
R=[('todo',W>=0),('13-18',Y<=2018),('19-22',(Y>=2019)&(Y<=2022)),('23-26',Y>=2023),('25-26',Y>=2025)]
def m1(k=250,cols=range(7),lam=(0,1,1.5),umb=(0,1),alto=1.5,L=None):
    L=L or [X[0][0],X[1][0]]; g=G[:,list(cols)]; Q=np.ones((N,2))
    for t in range(E,N):
        H=np.arange(S0,t); d=((g[H]-g[t])**2).sum(1); I=H[np.argpartition(d,min(k,len(H)-1))[:min(k,len(H))]]
        for j in (0,1): y=L[j][I]; s=y.mean()/(y.std()+1e-9)*len(I)**.5; Q[t,j]=0 if s<umb[0] else 1 if s<umb[1] else alto
    return Q
def igual(z,f): u=lambda q:pd.Series(q).rolling(250,min_periods=100).std().shift().values; return z*np.clip(np.nan_to_num(u(f)/u(z),nan=1,posinf=3),.3,3)
def lin(n,Q,o=X[0][0],r=X[1][0],w=W,rr=R):
    f=o+r; z=igual(Q[:,0]*o+Q[:,1]*r,f)[w]; d=z-f[w]; print(f'{n:34s} Sharpe {sh(f[w]):.2f}→{sh(z):.2f} dif {d.mean():+5.1f} t {t_(d):+.2f} |',' '.join(f'{k} {d[m].mean():+5.1f}' for k,m in rr[1:])); return d
print('\nVECINOS'); Q0=m1(); lin('original (250 días)',Q0)
for k in (100,150,200,350,500,700): lin(f'{k} días parecidos',m1(k))
lin('sin agrandar (solo apagar)',m1(alto=1)); lin('apagar solo si t<-0.5',m1(umb=(-.5,1))); lin('apagar si t<0.5',m1(umb=(.5,1.5)))
nm=list(Z.columns)
for i in range(7): lin('sin '+nm[i],m1(cols=[j for j in range(7) if j!=i]))
lin('solo volatilidad (vol, volrel)',m1(cols=[0,1]))
print('\nSOBRE EL BOT REAL (con sus capas), 2019–26, $ por MNQ base brutos')
S=pd.read_csv('/home/claude/bot-nasdaq/investigacion/congelado/serie_diaria_2019_2026.csv',parse_dates=['fecha']).set_index('fecha'); ix=pd.Series(np.arange(N),fd).reindex(S.index); print('fechas sin pareja',ix.isna().sum()); ok=ix.notna().values; S=S[ok]; q=Q0[ix[ok].astype(int)]
o=(S.orb_usd_1mnq*S.mnq_orb_base6/6).values; r=(S.ruido_usd_1mnq*S.mnq_ruido_base6/6).values; y=S.index.year.values; w=np.arange(len(S)); rr=[('t',w>=0),('19-22',y<=2022),('23-26',y>=2023),('25-26',y>=2025)]
print('control serie',round((o+r).mean(),2)); 
fr=lambda z,n:z-7*(n>0)*n/6
of,rf=o-7*(S.orb_usd_1mnq!=0)*S.mnq_orb_base6/6,r-7*(S.ruido_usd_1mnq!=0)*S.mnq_ruido_base6/6
d=lin('bot real + contexto (fricción 14)',q,of.values,rf.values,w,rr); lin('   solo apagar',np.minimum(q,1),of.values,rf.values,w,rr); z=pd.Series(d,S.index); print('por año',z.groupby(y).mean().round(1).to_dict()); print('sin sus 5 mejores días: dif',np.sort(d)[:-5].mean().round(2))
F1=(of+rf).values; Z1=igual(q[:,0]*of.values+q[:,1]*rf.values,F1); e=lambda x:(np.cumsum(x)-np.maximum.accumulate(np.cumsum(x))).min(); print('peor caída por MNQ base: real',round(e(F1)),'con contexto',round(e(Z1)))
np.save('Q0.npy',Q0)
