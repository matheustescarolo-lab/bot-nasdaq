import io,contextlib,os,re,glob; os.chdir('/home/claude/r19')
src=open('run.py').read().split("Dc={m:np.ones")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
bot=pd.Series(X[0][0]+X[1][0],fd)[:'2026-11-17']; orb=pd.Series(X[0][0],fd)[:'2026-11-17']; ru=pd.Series(X[1][0],fd)[:'2026-11-17']; P=P[:'2026-11-17']
gap=(P.o/P.c.shift()-1)*100; ret=(P.c/P.o-1)*1e4; dia=P.c.pct_change()*100
G={};Rr={}
for f in glob.glob('/home/claude/bot-nasdaq/extra/acciones/*.gz'):
    s=os.path.basename(f).split('ususd')[0]; x=pd.read_csv(f,parse_dates=['ny']); g=x.groupby(x.ny.dt.normalize()); o=g.open.first(); c=g.close.last(); a=(o/c.shift()-1)*100; r=(c/c.shift()-1)*100
    bad=a.abs()>35; a[bad]=np.nan; r[bad]=np.nan; G[s]=a; Rr[s]=r      # splits
G=pd.DataFrame(G).reindex(P.index); Rr=pd.DataFrame(Rr).reindex(P.index); print('acciones',G.shape,'faltan %',G['2019':].isna().mean().mean().round(3)*100)
cal=open('/home/claude/wt-r18/investigacion/scripts/calendario.py').read(); fe=lambda n:pd.DatetimeIndex(sorted(pd.to_datetime(re.search(n+r'\s*=\s*"""(.*?)"""',cal,re.S)[1].split())))
I=P.index; isin=lambda n:pd.Series(I.isin(fe(n)),I); W=(I>='2019-03-01'); nv=G.nvda; resto=G.drop(columns='nvda').abs().median(axis=1)
def comp(n,ev,y,blo=False,w=W):
    ev=ev.fillna(False).astype(bool); a=y[w&ev.values].dropna(); b=y[w&~ev.values].dropna(); d=a.mean()-b.mean()
    if blo:
        z=y[w].dropna(); e=ev.reindex(z.index).astype(float); m=e.mean(); s=(e-m)*(z-z.mean()); u=np.array([s.values[i:i+20].sum() for i in range(0,len(s),20)]); se=np.sqrt((u**2).sum())/((e-m)**2).sum(); t=d/se
    else: t=d/np.sqrt(a.var()/len(a)+b.var()/len(b))
    h=lambda i,j:(y[w&ev.values][i:j].mean()-y[w&~ev.values][i:j].mean()); hs=(h('2013' if w is not W else '2019','2022'),h('2023','2026'))
    print(f'{n:46s} días {len(a):4d} | evento {a.mean():+7.1f} resto {b.mean():+6.1f} | t {t:+.2f} | 1.ª {hs[0]:+6.1f} 2.ª {hs[1]:+6.1f} | 25-26 n {len(a["2025":])} {a["2025":].mean():+.1f}'); return t
def direc(n,ev,sg,w=W):
    ev=ev.fillna(False).astype(bool)&(sg!=0); y=(ret*sg)[w&ev.values].dropna(); t=y.mean()/y.std()*len(y)**.5; print(f'{n:46s} días {len(y):4d} | sigue {y.mean():+7.1f} pb, acierta {(y>0).mean():.0%} | t {t:+.2f} | 1.ª {y[:"2022"].mean():+6.1f} 2.ª {y["2023":].mean():+6.1f} | 25-26 n {len(y["2025":])} {y["2025":].mean():+.1f}'); return t
s=np.sign
comp('T1 hueco Nasdaq ≥1%: bot',gap.abs()>=1,bot); direc('T2 hueco Nasdaq ≥1%: dirección',gap.abs()>=1,s(gap))
comp('T3 Nvidia ±5% ayer: bot',Rr.nvda.abs().shift()>=5,bot); comp('T4 Nvidia hueco ≥3%: bot',nv.abs()>=3,bot); comp('T5 polémica solo de Nvidia: bot',(nv.abs()>=3)&(resto<.7),bot); direc('T6 Nvidia hueco ≥3%: dirección',nv.abs()>=3,s(nv))
comp('T7 5+ acciones con hueco ≥3%: bot',(G.abs()>=3).sum(axis=1)>=5,bot); direc('T8 CPI: dirección',isin('CPI'),s(gap)); direc('T9 NFP: dirección',isin('NFP'),s(gap)); comp('T10 día después de la Fed: bot',isin('FOMC').shift().fillna(False),bot)
comp('T11 5 días tras Nvidia ±8%: bot',(Rr.nvda.abs()>=8).astype(float).shift().rolling(5,min_periods=1).max()>0,bot,True)
sub=pd.Series(((I>='2015-12-16')&(I<='2018-12-19'))|((I>='2022-03-16')&(I<='2023-07-26'))|(I>='2026-09-16'),I); w13=I>='2013-01-01'; comp('T12 ciclo de subidas de tasas: bot',sub,bot,True,w13)
print('\nT12 detalle $/día:'); 
for n,a,b in (('subidas 2015-18','2015-12-16','2018-12-19'),('bajadas 2019-20','2019-07-31','2020-03-15'),('tasa cero 2020-22','2020-03-16','2022-03-15'),('subidas 2022-23','2022-03-16','2023-07-26'),('pausa y bajadas','2023-07-27','2026-09-15'),('subidas 2026','2026-09-16','2026-11-17')): y=bot[a:b]; print(f'  {n:20s} n {len(y):4d} {y.mean():+6.1f} (t {y.mean()/y.std()*len(y)**.5:+.1f})')
print('\nINFORMATIVO'); mv=dia.abs(); q=bot[W]; 
for lo,hi in ((0,.5),(.5,1),(1,2),(2,3),(3,99)): m=(mv[W]>=lo)&(mv[W]<hi); print(f'  Nasdaq se movió {lo}-{hi}%: {m.mean():.0%} de los días, bot {q[m].mean():+7.1f}, aporta {q[m].sum()/q.sum():.0%} de la ganancia')
tr=(P.c-P.o).abs()/(P.h-P.l); m=tr[W]>.7; print(f'  días con tendencia limpia (>70% del rango): {m.mean():.0%}, bot {q[m].mean():+.1f}; el resto {q[~m].mean():+.1f}')
big=dia[(dia.abs()>=3)&W]; on=(gap/dia)[big.index]; print('  días de ±3%:',len(big),'| parte del movimiento que ya venía en el hueco:',f'{on.median():.0%}')
print('  bot en días ±3%: baja',q[dia[W]<=-3].mean().round(1),'sube',q[dia[W]>=3].mean().round(1))
print('  Nvidia: correlación diaria con el Nasdaq 2025-26',Rr.nvda['2025':].corr(dia['2025':]).round(2),'| 2019-24',Rr.nvda['2019':'2024'].corr(dia['2019':'2024']).round(2))
pd.DataFrame(dict(bot=bot,gap=gap,ret=ret,dia=dia,nv=nv,nvd=Rr.nvda,resto=resto,n3=(G.abs()>=3).sum(axis=1))).to_pickle('/home/claude/r20/ev.pkl')
