import io,contextlib
buf=io.StringIO()
with contextlib.redirect_stdout(buf):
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

Q=m1(); print('decisión por sesión (rango, ruido):'); print(pd.DataFrame(Q[-21:],fd[-21:],['rango','ruido']).T.to_string())
o,r=X[0][0],X[1][0]; z=igual(Q[:,0]*o+Q[:,1]*r,o+r)[-21:]; print('21 sesiones 18-nov→18-dic: fijo',round((o+r)[-21:].mean(),1),'con contexto',round(z.mean(),1))
t=N-1; 
# decisión para la próxima sesión (22-dic no está en los datos): contexto con el cierre del 18-dic
Zn=pd.DataFrame({'vol':np.log(v14),'volrel':np.log(v14/v14.rolling(250,min_periods=100).median()),'r20':P.c.pct_change(20),'ma200':P.c/P.c.rolling(200,min_periods=100).mean()-1,'limpieza':((P.c-P.o).abs()/(P.h-P.l)).rolling(20).mean(),'hueco':(P.o/pc-1).abs().rolling(20).mean(),'r1':P.c.pct_change()}).iloc[-1]
g=((Zn-Z.mean())/Z.std()).clip(-3,3); print('contexto al cierre del 18-dic:',g.round(1).to_dict()); H=np.arange(S0,N); I=H[np.argsort(((G[H]-g.values)**2).sum(1))[:250]]
print('años parecidos:',pd.Series(fd[I].year).value_counts().sort_index().to_dict(),'| t rango',round(o[I].mean()/o[I].std()*250**.5,2),'t ruido',round(r[I].mean()/r[I].std()*250**.5,2))
