from run import *
# 1) futuro: se ensucia todo desde una fecha y las predicciones anteriores no deben cambiar
p,_=predecir(L,'2013-01-01'); c=np.where(I>='2022-01-03')[0][0]; L2=L.copy(); L2.iloc[c:]=np.random.default_rng(0).normal(size=L2.iloc[c:].shape); y2=y.copy(); y2.iloc[c:]=99; p2,_=predecir(L2,'2013-01-01',y2); print('cambia el pasado al ensuciar el futuro:',np.nanmax(np.abs(p.values[:c]-p2.values[:c])))
# 1b) recalcular a mano los datos de un día
t=np.where(I=='2024-08-05')[0][0]; d,m,o,h,l,cl,v=D[t]; a=m<600; ay=[((D[k][3].max()-D[k][4].min())/D[k][2][0]*100) for k in range(t-14,t)]; print('v14 a mano',round(np.log(np.mean(ay)),6),L.v14.iloc[t].round(6),'| apertura',round(np.log((h[a].max()-l[a].min())/o[0]*100/np.mean(ay)),6),L.r_ap.iloc[t].round(6),'| hueco',round(abs(o[0]/D[t-1][5][-1]-1)*100/np.mean(ay),6),L.hueco.iloc[t].round(6),'| VIX usado',round(math.exp(L['vix/v14'].iloc[t])*np.mean(ay),2),'cierre previo',pd.read_csv('vix.csv',index_col=0).loc['2024-08-02','price'])
# 2) ¿aporta sobre un dato simple?
for n in ('vix/v14','r_ap','hueco'): s=spearmanr(L[n][p.notna()],y[p.notna()]); print('solo',n,round(s[0],3))
print('modelo',round(spearmanr(p.dropna(),y[p.notna()])[0],3))
# 3) por estrategia
z,q=mult(p,'U2'); W=np.where(q.notna())[0]; W=W[W<=fin]; T3=np.digitize(q.values[W],[1/3,2/3])
for n,x in (('rango',o1),('ruido',r1)): print(n,[f'{x[W][T3==k].mean():+.1f}' for k in range(3)])
# 4) bot real con capas
g=pd.read_pickle('/tmp/estudio/rg_27500.pkl'); print(type(g), getattr(g,'shape',None), g.columns.tolist() if hasattr(g,'columns') else (list(g)[:5] if hasattr(g,'__iter__') else ''))
