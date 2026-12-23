import io,contextlib,os,re,glob,math; os.chdir('/home/claude/r19')
src=open('run.py').read().split("Dc={m:np.ones")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
os.chdir('/home/claude/r21'); I=fd; o1=X[0][0]; r1=X[1][0]; fijo=o1+r1
p10=[];p55=[];ro=[];vo=[]
for d,m,o,h,l,c,v in D:
    a=m<600; i=np.where(m>=600)[0]; k=np.where(m<=950)[0]; p10.append(o[i[0]] if len(i) else np.nan); p55.append(c[k[-1]]); ro.append((h[a].max()-l[a].min())/o[0]*100); vo.append(v[a].sum())
p10=np.array(p10);p55=np.array(p55); V14=v14.shift()          # rango medio de los 14 días ANTERIORES
y=pd.Series(np.abs(p55/p10-1)*100,I)/V14
S=lambda x:pd.Series(x,I); vix=pd.read_csv('vix.csv',index_col=0,parse_dates=True).price.reindex(I).ffill(limit=2).shift()   # cierre de ayer
gap=(P.o/pc-1)*100; ex=lambda f,c,dt=None:pd.read_csv(f'{R0}/extra/{f}',index_col=0,parse_dates=True)[c]
gex=ex('dix_gex.csv','gex').reindex(I).ffill(limit=2).shift(); fomc=S([float(d in F) for d in I])
L=pd.DataFrame({'v14':np.log(V14),'v5/v14':np.log(rg.rolling(5).mean().shift()/V14),'vix/v14':np.log(vix/V14),'dvix':np.log(vix/vix.shift()),'hueco':gap.abs()/V14,'r_ayer':np.log(rg.shift()/V14),'r_ap':np.log(S(ro)/V14),'gex':gex.expanding(250).rank(pct=True),'fed':fomc,'fed+1':fomc.shift().fillna(0)})
cu=pd.read_csv(f'{R0}/extra/vix_curva.csv',index_col=0,parse_dates=True).reindex(I).ffill(limit=2).shift()
cal=open(f'{R0}/investigacion/scripts/calendario.py').read(); fe=lambda n:set(pd.to_datetime(re.search(n+r'\s*=\s*"""(.*?)"""',cal,re.S)[1].split()))
VO=S(vo); Gp={};Rr={}
for f in glob.glob(f'{R0}/extra/acciones/*.gz'):
    s=os.path.basename(f).split('ususd')[0]; x=pd.read_csv(f,parse_dates=['ny']); g=x.groupby(x.ny.dt.normalize()); oo=g.open.first(); cc=g.close.last(); a=(oo/cc.shift()-1)*100; b=(cc/cc.shift()-1)*100; bad=a.abs()>35; a[bad]=np.nan; b[bad]=np.nan; Gp[s]=a; Rr[s]=b
Gp=pd.DataFrame(Gp).reindex(I); Rr=pd.DataFrame(Rr).reindex(I); up=(Gp>0).sum(axis=1)/Gp.notna().sum(axis=1); ub=((Rr>0).sum(axis=1)/Rr.notna().sum(axis=1)).shift()
g=pd.read_csv('/home/claude/bot-nasdaq/reportes_gigantes.csv',parse_dates=['fecha']); rep=S([float(i in set(g.fecha)) for i in I])
C=L.assign(v9=np.log(cu['^VIX9D']/cu['^VIX']),v3=np.log(cu['^VIX']/cu['^VIX3M']),vol=np.log(VO/VO.rolling(14).mean().shift()),cpi=[float(d in fe('CPI')) for d in I],nfp=[float(d in fe('NFP')) for d in I],rep=rep.shift().fillna(0),lado=(2*up-1).abs(),ampl=(2*ub-1).abs(),disp=Gp.std(axis=1)/V14)
C[I<'2019-01-15']=np.nan
fin=np.where(I<='2026-11-17')[0][-1]
def predecir(M,ini,ycol=y):
    A=M.values; yy=np.sqrt(ycol.values); ok=np.isfinite(A).all(1)&np.isfinite(yy); p=np.full(N,np.nan); mes=None
    for t in range(np.where(I>=ini)[0][0],fin+1):
        if not np.isfinite(A[t]).all(): continue
        if mes!=(I[t].year,I[t].month):
            h=np.where(ok[:t])[0]
            if len(h)<500: continue
            mes=(I[t].year,I[t].month); mu=A[h].mean(0); s=A[h].std(0)+1e-9; Q=(A[h]-mu)/s; b0=yy[h].mean(); w=np.linalg.solve(Q.T@Q+10*np.eye(Q.shape[1]),Q.T@(yy[h]-b0))
        p[t]=b0+((A[t]-mu)/s).clip(-4,4)@w
    return S(p),dict(zip(M.columns,w.round(3)))
def mult(p,uso):
    k=p.dropna(); q=k.rolling(251,min_periods=100).apply(lambda z:(z[:-1]<z[-1]).mean(),raw=True); q=q.reindex(I); z=np.ones(N); v=q.values; lo=v<1/3; hi=v>=2/3
    if uso=='U1': z[lo]=0
    else: z[lo]=.5; z[hi]=1.5
    return z,q
def igual(z,f): u=lambda q:pd.Series(q).rolling(250,min_periods=100).std().shift().values; return z*np.clip(np.nan_to_num(u(f)/u(z),nan=1,posinf=3),.3,3)
t_=lambda x:x.mean()/x.std(ddof=1)*math.sqrt(len(x)); sh=lambda x:x.mean()/x.std()*math.sqrt(252); from scipy.stats import spearmanr
if __name__=='__main__':
    rng=np.random.default_rng(5)
    for n,M,ini,cort in (('LARGO',L,'2013-01-01',('2013-18','2019-26')),('COMPLETO',C,'2021-01-01',('2021-23','2024-26'))):
        p,w=predecir(M,ini); z,q=mult(p,'U1'); W=np.where(q.notna())[0]; W=W[W<=fin]; Y=I[W].year.values
        print(f'\n=== {n}: {len(W)} días desde {I[W[0]].date()}'); print('pesos finales',w)
        for a,b in ((0,3000),(0,2018),(2019,2022),(2023,2026),(2025,2026)):
            m=(Y>=a)&(Y<=b)
            if m.sum()>100: s=spearmanr(p.values[W][m],y.values[W][m]); s2=spearmanr(p.values[W][m],fijo[W][m]); print(f'  {max(a,Y[0])}-{min(b,2026)}: correlación predicción–movimiento {s[0]:+.3f} (p {s[1]:.4f}) | predicción–$ del bot {s2[0]:+.3f} (p {s2[1]:.3f})')
        qi=q.values[W]; T3=np.digitize(qi,[1/3,2/3]); ry=pd.Series(y.values[W]).rolling(1).mean().values; qu=ry<np.quantile(ry,1/3)
        for k,nm in enumerate(('quieto','medio','movido')): m=T3==k; b=fijo[W][m]; print(f'  dice {nm:7s} {m.sum():4d} días | movimiento {ry[m].mean():.3f} | de verdad quietos {qu[m].mean():.0%} | bot {b.mean():+6.1f} (t {t_(b):+.1f})',' '.join(f'{a}-{bb} {fijo[W][m&(Y>=a)&(Y<=bb)].mean():+.0f}' for a,bb in ((Y[0],2018),(2019,2022),(2023,2026)) if (m&(Y>=a)&(Y<=bb)).any()))
        for uso in ('U1','U2'):
            z,_=mult(p,uso); f=fijo[W]; x=igual(z*fijo,fijo)[W]; d=x-f; pl=[]
            for _ in range(1000):
                zz=np.ones(N); zz[W]=np.roll(z[W],rng.integers(30,len(W)-30)); pl.append((igual(zz*fijo,fijo)[W]-f).mean())
            a,b=cort[0].split('-'); m=Y<=2000+int(b); print(f'  {uso}: fijo {f.mean():.1f} (Sharpe {sh(f):.2f}) → {x.mean():.1f} ({sh(x):.2f}) | dif {d.mean():+.2f} t {t_(d):+.2f} | {cort[0]} {d[m].mean():+.1f}, {cort[1]} {d[~m].mean():+.1f}, 25-26 {d[Y>=2025].mean():+.1f} | supera al {np.mean(np.array(pl)<d.mean()):.0%}')
        yq=pd.Series(y.values[W]); or_=yq.rolling(251,min_periods=100).apply(lambda z:(z[:-1]<z[-1]).mean(),raw=True).fillna(.5).values; zz=np.ones(N); zz[W[or_<1/3]]=0; x=igual(zz*fijo,fijo)[W]; print(f'  TECHO (acertando siempre el tercio quieto): {fijo[W].mean():.1f} → {x.mean():.1f}/día, Sharpe {sh(x):.2f}')
