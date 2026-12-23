import sys,struct,subprocess,math,re; sys.path.insert(0,'/home/claude/r13')
from motor2 import *
R0='/home/claude/wt-r18'; txt=open('/home/claude/wt-gig/investigacion/gigantes_enero/prueba.py').read()
F=set(pd.to_datetime(re.search(r'FOMC="""(.*?)"""',open(f'{R0}/investigacion/scripts/calendario.py').read(),re.S).group(1).split()))|set(pd.to_datetime(re.findall(r'\d{4}-\d\d-\d\d',txt.split('FED11 = ')[1].split('.split())')[0])))
D=[d for d in dias(f'{R0}/extra/nsx_m5_2011_2018.csv') if d[0]<pd.Timestamp('2019-01-01')]+dias(f'{R0}/historia_nas_dukascopy.csv'); T=dias(f'{R0}/historia_ustec_m5.csv'); D+= [d for d in T if d[0]>D[-1][0]]   # 18-nov→18-dic de Tickmill, solo para ver a qué se parece hoy
with open('d.bin','wb') as f:
    f.write(struct.pack('i',len(D)))
    for d,m,o,h,l,c,v in D: n=min(len(m),80); f.write(struct.pack('ii',n,int(d in F))); f.write(np.column_stack([m,o,h,l,c,v])[:n].astype('f8').tobytes())
b=[30,0,1,150,0,955,955,.006,0]; ch=lambda b,j,v:[v if i==j else x for i,x in enumerate(b)]
A=[b,ch(b,0,15),ch(b,0,60),ch(b,1,1),ch(b,1,2),ch(b,4,2),ch(b,5,840)]; q=[1,30,2,0,1,200,.01,600,950,0]; Bz=[q,ch(q,0,.7),ch(q,0,1.3),ch(q,3,1),ch(q,3,2),ch(q,1,15),ch(q,1,60)]
X=[]
for n,K in (('A',A),('B',Bz)): np.array(K,float).tofile(n+'.cfg'); subprocess.run(['./g','d.bin',n+'.cfg',n,n+'.f4'],check=True); X.append(np.fromfile(n+'.f4','f4').reshape(7,-1).astype(float))
fd=pd.DatetimeIndex([d[0] for d in D]); N=len(fd)
P=pd.DataFrame([(o[0],h.max(),l.min(),c[-1]) for _,m,o,h,l,c,v in D],columns=list('ohlc'),index=fd); pc=P.c.shift()
rg=(P.h-P.l)/P.o*100; v14=rg.rolling(14).mean()
Z=pd.DataFrame({'vol':np.log(v14),'volrel':np.log(v14/v14.rolling(250,min_periods=100).median()),'r20':P.c.pct_change(20),'ma200':P.c/P.c.rolling(200,min_periods=100).mean()-1,'limpieza':((P.c-P.o).abs()/(P.h-P.l)).rolling(20).mean(),'hueco':(P.o/pc-1).abs().rolling(20).mean(),'r1':P.c.pct_change()}).shift()
E=np.where(fd>='2013-01-01')[0][0]; S0=130
mu=Z.expanding(min_periods=100).mean(); sd=Z.expanding(min_periods=100).std(); G=((Z-mu)/sd).clip(-3,3).values   # normalizado solo con el pasado
def dec(idx):  # decisiones a partir de los días elegidos
    W=[];V=[]
    for L in X:
        y=L[:,idx]; m=y.mean(1); s=y.std(1)+1e-9; t=m[0]/s[0]*math.sqrt(len(idx)); W.append(0 if t<0 else 1 if t<1 else 1.5); V.append(int((m/s).argmax()))
    return W+V
def km(Q,k=4,it=50):
    r=np.random.default_rng(0); C=Q[r.choice(len(Q),k,replace=False)]
    for _ in range(it):
        a=((Q[:,None]-C[None])**2).sum(2).argmin(1); C2=np.array([Q[a==j].mean(0) if (a==j).any() else C[j] for j in range(k)])
        if np.allclose(C,C2): break
        C=C2
    return C
Dc={m:np.ones((N,4)) for m in ('M1','M2','M3')}; mes=None; par=[]
for t in range(E,N):
    H=np.arange(S0,t); d=((G[H]-G[t])**2).sum(1); an=H[np.argsort(d)[:250]]; Dc['M1'][t]=dec(an)
    if t>=N-20: par+=list(fd[an].year)
    if mes!=(fd[t].year,fd[t].month): mes=(fd[t].year,fd[t].month); C=km(G[H]); 
    a=((G[H][:,None]-C[None])**2).sum(2).argmin(1); e=((G[t]-C)**2).sum(1).argmin(); I=H[a==e]; Dc['M2'][t]=dec(I) if len(I)>=60 else [1,1,0,0]
    Dc['M3'][t]=dec(np.arange(t-60,t))
fijo=X[0][0]+X[1][0]
def pnl(Q,modo):
    z=np.zeros(N); r=np.arange(N)
    if modo=='D1': z=Q[:,0]*X[0][0]+Q[:,1]*X[1][0]
    else: z=X[0][Q[:,2].astype(int),r]+X[1][Q[:,3].astype(int),r]
    return z
def igual(z):  # mismo riesgo que el fijo, con el año anterior
    a=pd.Series(fijo).rolling(250,min_periods=100).std().shift().values; s=pd.Series(z).rolling(250,min_periods=100).std().shift().values; return z*np.clip(np.nan_to_num(a/s,nan=1,posinf=3),.3,3)
fin=np.where(fd<='2026-11-17')[0][-1]; W=np.arange(E,fin+1); t_=lambda x:x.mean()/x.std(ddof=1)*math.sqrt(len(x)); sh=lambda x:x.mean()/x.std()*math.sqrt(252); Y=fd[W].year.values
per={'2013-18':Y<=2018,'2019-22':(Y>=2019)&(Y<=2022),'2023-26':Y>=2023,'2025-26':Y>=2025}
print('días',len(W)); f=fijo[W]; print(f'FIJO            ${f.mean():6.1f}/día Sharpe {sh(f):.2f} |',' '.join(f'{k} {f[m].mean():6.1f}' for k,m in per.items()))
rng=np.random.default_rng(3); sal={}
for m in Dc:
    for mo in ('D1','D2'):
        z=igual(pnl(Dc[m],mo))[W]; d=z-f; pl=[]
        for _ in range(500):
            k=rng.integers(60,len(W)-60); Q=Dc[m].copy(); Q[W]=np.roll(Dc[m][W],k,axis=0); pl.append((igual(pnl(Q,mo))[W]-f).mean())
        sal[m+mo]=z; print(f'{m}-{mo}           ${z.mean():6.1f}/día Sharpe {sh(z):.2f} | dif {d.mean():+5.1f} t {t_(d):+.2f} |',' '.join(f'{k} {d[q_].mean():+6.1f}' for k,q_ in per.items()),f'| supera al {np.mean(np.array(pl)<d.mean()):.0%} del contexto equivocado')
print('\nTECHO (sabiendo de antemano la mejor variante de cada año):'); z=sum(np.concatenate([L[np.argmax(L[:,W[Y==y]].mean(1)/L[:,W[Y==y]].std(1))][W[Y==y]] for y in np.unique(Y)]) for L in X); print(f'  ${z.mean():.1f}/día Sharpe {sh(z):.2f}')
c=pd.Series(par).value_counts(normalize=True).sort_index(); base=pd.Series(fd[S0:N-20].year).value_counts(normalize=True).sort_index(); print('\nA QUÉ SE PARECEN las últimas 20 sesiones (21-nov→18-dic): % de los días parecidos, y veces sobre lo normal'); print(' '.join(f'{y}:{v:.0%}({v/base[y]:.1f}x)' for y,v in c.items()))
print('contexto de hoy (desviaciones sobre lo normal):',dict(zip(Z.columns,G[-1].round(1)))); print('por año, fijo $/día:',pd.Series(f).groupby(Y).mean().round(0).astype(int).to_dict())
print('M1-D1 apagó: rango',f'{(Dc["M1"][W,0]==0).mean():.0%}','ruido',f'{(Dc["M1"][W,1]==0).mean():.0%}')
