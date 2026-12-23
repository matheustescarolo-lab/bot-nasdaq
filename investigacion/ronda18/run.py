import numpy as np,pandas as pd,math,pickle
fd=pd.DatetimeIndex(pd.read_pickle('f_duk.pkl')); ft=pd.DatetimeIndex(pd.read_pickle('f_tick.pkl'))
M={n:np.fromfile(f'{n}_duk.f4','f4').reshape(-1,len(fd)) for n in 'ABC'}; MT={n:np.fromfile(f'{n}_tick.f4','f4').reshape(-1,len(ft)) for n in 'ABC'}
KC={n:np.load(n+'_cfg.npy') for n in 'ABC'}
def sh(X): s=X.std(1); return np.where(s>1e-6,X.mean(1)/np.where(s>1e-6,s,1),-9)
def shp(x): return x.mean()/x.std()*math.sqrt(252) if x.std()>0 else 0
t_=lambda x: x.mean()/x.std(ddof=1)*math.sqrt(len(x))
def top(X,n): s=sh(X); s[(X!=0).mean(1)<.25]=-9; return np.argsort(-s)[:n]
def par(XA,XB,XC,ia,ib,ic):
    a,b=XA[ia],XB[ib]; ma,mb=a.mean(1),b.mean(1); T=a.shape[1]; cov=(a-ma[:,None])@(b-mb[:,None]).T/T; S=(ma[:,None]+mb[None])/np.sqrt(np.maximum(a.var(1)[:,None]+b.var(1)[None]+2*cov,1e-9))
    i,j=np.unravel_index(S.argmax(),S.shape); y=a[i]+b[j]; best=S.max(); k=None; c=XC[ic]; z=y[None]+c; s2=sh(z)
    if s2.max()>best: k=ic[s2.argmax()]; best=s2.max()
    return ia[i],ib[j],k,best*math.sqrt(252)
def recetas(tr):
    X={n:M[n][:,tr] for n in 'ABC'}; base=X['A'][0]+X['B'][0]; sd=base.std()
    ia,ib,ic=top(X['A'],50),top(X['B'],50),top(X['C'],50); i,j,k,s=par(X['A'],X['B'],X['C'],ia,ib,ic)
    f1=lambda Q: Q['A'][i]+Q['B'][j]+(Q['C'][k] if k is not None else 0); e1=sd/f1(X).std()
    ja,jb=top(X['A'],100),top(X['B'],100); f2=lambda Q: Q['A'][ja].mean(0)+Q['B'][jb].mean(0); e2=sd/f2(X).std()
    return (lambda Q:f1(Q)*e1),(lambda Q:f2(Q)*e2),(i,j,k,s)
act=lambda Q:Q['A'][0]+Q['B'][0]
def linea(n,y,b): d=y-b; return f'{n:14s} ${y.mean():6.1f}/día Sharpe {shp(y):5.2f} | bot actual ${b.mean():6.1f} Sharpe {shp(b):5.2f} | dif {d.mean():+6.1f} t {t_(d):+.2f}'
R=np.where(fd>='2025-01-01')[0]; print('días 2025-26',len(R))
print('\n1. CON TRAMPA (elegir y medir en 2025-26)'); r1,r2,info=recetas(R); 
for n,r in (('R1 la mejor',r1),('R2 promedio',r2)): print(linea(n,r(M)[R],act(M)[R])); y=pd.Series(r(M),fd); b=pd.Series(act(M),fd); print('   esa misma por año:',y[60:].groupby(y[60:].index.year).mean().round(0).astype(int).to_dict(),'| actual:',b[60:].groupby(b[60:].index.year).mean().round(0).astype(int).to_dict())
print('R1 elegida: A',KC['A'][info[0]],'B',KC['B'][info[1]],'C',None if info[2] is None else KC['C'][info[2]],'Sharpe',round(info[3],2)); real=info[3]
print('\n3. DENTRO DE 2025-26 SIN TRAMPA'); bl=np.array_split(R,4); O1=np.zeros(len(fd));O2=O1.copy();g1=g2=0
for q in range(4):
    te=bl[q]; tr=np.concatenate([bl[z] for z in range(4) if z!=q]); a,b,inf=recetas(tr); O1[te]=a(M)[te];O2[te]=b(M)[te]; w=act(M)[te]; g1+=O1[te].mean()>w.mean(); g2+=O2[te].mean()>w.mean()
    print(f'  bloque {fd[te[0]].date()}→{fd[te[-1]].date()}: R1 {O1[te].mean():6.1f}  R2 {O2[te].mean():6.1f}  actual {w.mean():6.1f}  (Sharpe de R1 en entrenamiento {inf[3]:.1f})')
print(linea('R1',O1[R],act(M)[R]),'bloques',g1); print(linea('R2',O2[R],act(M)[R]),'bloques',g2)
print('\n4. MISMA RECETA CADA SEMESTRE, 24 meses previos'); P1=[];P2=[];B0=[];I=[]
for s in pd.date_range('2021-01-01','2026-07-01',freq='6MS'):
    tr=np.where((fd<s)&(fd>=max(s-pd.DateOffset(months=24),fd[60])))[0]; te=np.where((fd>=s)&(fd<s+pd.DateOffset(months=6)))[0]; a,b,inf=recetas(tr); P1.append(a(M)[te]);P2.append(b(M)[te]);B0.append(act(M)[te]); print(f'  {s.date()} R1 {P1[-1].mean():6.1f} R2 {P2[-1].mean():6.1f} actual {B0[-1].mean():6.1f}')
P1,P2,B1=map(np.concatenate,(P1,P2,B0)); print(linea('R1',P1,B1)); print(linea('R2',P2,B1))
print('\n5. EXAMEN FINAL 18-nov a 18-dic-2026 (Tickmill)'); te=np.where(ft>='2026-11-18')[0]; print('sesiones',len(te))
for n,r in (('R1 la mejor',r1),('R2 promedio',r2)): print(linea(n,r(MT)[te],act(MT)[te]))
z=np.where((ft>=pd.Timestamp('2025-11-01'))&(ft<='2026-11-17'))[0]; print('control de fuentes nov-25→nov-26, actual: Tickmill',act(MT)[z].mean().round(1),'Dukascopy',act(M)[fd>='2025-11-01'].mean().round(1))
print('\n2. SUERTE: Sharpe de R1 con ventaja cero'); X={n:M[n][:,R]-M[n][:,R].mean(1,keepdims=True)*(1) for n in 'ABC'}; act_ok={n:(M[n][:,R]!=0).mean(1)>=.25 for n in 'ABC'}; X={n:X[n][act_ok[n]] for n in 'ABC'}; Q2={n:X[n]**2 for n in 'ABC'}
rng=np.random.default_rng(1); T=len(R); S=[]
for b in range(1000):
    i=np.concatenate([(s+np.arange(10))%T for s in rng.integers(T,size=T//10+1)])[:T]; w=np.bincount(i,minlength=T).astype('f4')/T; ix={}
    for n in 'ABC': m=X[n]@w; v=Q2[n]@w-m*m; ix[n]=np.argsort(-m/np.sqrt(np.maximum(v,1e-6)))[:50]
    S.append(par(X['A'][ix['A']][:,i],X['B'][ix['B']][:,i],X['C'][ix['C']][:,i],np.arange(50),np.arange(50),np.arange(50))[3])
S=np.array(S); print(f'pura suerte: mediana {np.median(S):.2f}, p95 {np.quantile(S,.95):.2f} | R1 real {real:.2f}, supera al {(S<real).mean():.1%} de la suerte')
pickle.dump(dict(O1=O1,O2=O2,info=info,S=S),open('res.pkl','wb'))
