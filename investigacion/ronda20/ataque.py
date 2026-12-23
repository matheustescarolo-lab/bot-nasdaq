import pandas as pd,numpy as np
d=pd.read_pickle('ev.pkl')['2019-03-01':]; ay=d.nvd.shift(); nas=d.dia.shift()
def r(n,e,y=d.bot,u=None):
    u=pd.Series(True,d.index) if u is None else u; a=y[u&e].dropna(); b=y[u&~e].dropna(); t=(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b)); print(f'{n:52s} n {len(a):4d} evento {a.mean():+7.1f} resto {b.mean():+6.1f} t {t:+.2f}'); return t
print('Umbral (¿meseta?)'); [r(f' Nvidia ±{k}% ayer',ay.abs()>=k) for k in (3,4,5,6,7,8)]
print('Signo'); r(' subió ≥5%',ay>=5); r(' bajó ≥5%',ay<=-5)
g=pd.read_csv('/home/claude/wt-r18/extra/reportes_gigantes.csv') if __import__('os').path.exists('/home/claude/wt-r18/extra/reportes_gigantes.csv') else None
print('reportes', None if g is None else (g.columns.tolist(), len(g)))
f=nas>-1; print('Solo días que el filtro de caída del bot deja pasar (ayer > -1%)'); r(' Nvidia ±5% ayer',ay.abs()>=5,u=f)
print('Controlando que el Nasdaq también se movió ayer'); r(' Nasdaq ±2% ayer',nas.abs()>=2); r(' Nvidia ±5% y Nasdaq < 1.5%',(ay.abs()>=5)&(nas.abs()<1.5)); r(' Nvidia ±5% y Nasdaq ≥ 1.5%',(ay.abs()>=5)&(nas.abs()>=1.5))
X=np.column_stack([np.ones(len(d)),(ay.abs()>=5).astype(float),nas.abs().fillna(0),(nas<=-1).astype(float)]); y=d.bot.values; ok=~np.isnan(y); X=X[ok];y=y[ok]; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; iX=np.linalg.inv(X.T@X); V=iX@(X.T*e**2)@X@iX; print('  regresión: efecto Nvidia',b[1].round(1),'t',(b[1]/V[1,1]**.5).round(2))
print('Años',(d.bot[ay.abs()>=5]).groupby(lambda i:i.year).agg(['count','mean']).round(0).T.to_string())
z=[]; rng=np.random.default_rng(1); e=(ay.abs()>=5).values; b0=d.bot.fillna(0).values
for k in rng.integers(20,len(b0)-20,4000): s=np.roll(e,k); z.append(b0[s].mean()-b0[~s].mean())
print('placebo por corrimiento: percentil',(np.array(z)<b0[e].mean()-b0[~e].mean()).mean().round(3))
