# recálculo sin usar prueba.py ni contexto.py: calendario y tamaños escritos de nuevo
# uso: python3 recalculo.py CARPETA_DEL_ESTUDIO
import pandas as pd,numpy as np,pickle,re,os,sys
AQUI=os.path.dirname(os.path.abspath(__file__)); EST=sys.argv[1]
R=pd.read_csv(os.path.join(AQUI,'reportes_sec.csv'),dtype=str).fillna(''); t=pd.to_datetime(R.aceptado_utc,utc=True).dt.tz_convert('America/New_York')
P=pickle.load(open(os.path.join(EST,'pesos_2011.pkl'),'rb')); f=pd.DatetimeIndex(P['fechas']); Co,Wo,Cr,Wr=[x.copy() for x in pickle.load(open(os.path.join(EST,'rg_2011.pkl'),'rb'))]
txt=open(os.path.join(AQUI,'prueba.py'),encoding='utf-8').read(); F=pd.to_datetime(re.findall(r'\d{4}-\d\d-\d\d',txt.split('FED11 = ')[1].split('.split())')[0])); Co[f.isin(F)]=0
x=pd.read_csv(os.path.join(EST,'nsx3_2011_2018.csv'),parse_dates=['ny']).set_index('ny').between_time('09:30','15:59'); g=x.groupby(x.index.normalize()); d=pd.DataFrame({'h':g.high.max(),'l':g.low.min(),'c':g.close.last(),'n':g.size()})
falta=f.difference(d.index); print('sesiones fuera de mi tabla',len(falta)); 

# usar solo las sesiones completas que usa el motor: ventana de las 20 previas a f[0] incluida
d=d[d.n>=70]; r=(d.h-d.l); v=(r.rolling(14).mean().shift()/d.c.shift()).reindex(f); ret=(d.c.shift()/d.c.shift(2)-1).reindex(f)
w=(v.rolling(250,min_periods=60).median().fillna(v.expanding().median())/v).clip(.5,1.5).values
def cal(L,sin=()):
    e=np.zeros(len(f),bool); pos={k:i for i,k in enumerate(f)}
    for s,a,p,z in zip(R.simbolo,R.forma,R.puntos,t):
        if s not in L or s in sin: continue
        m=z.hour*60+z.minute; k=z.normalize().tz_localize(None)
        if s=='ASML':
            if not(a=='6-K' and m<420 and 12<=z.day<=29 and z.month in(1,4,7,10)): continue
        elif not(a=='8-K' and '2.02' in p): continue
        if s=='TSLA' and z.day<=5 and z.month in(1,4,7,10): continue
        if k not in pos: continue
        if m<570: e[pos[k]]=1
        elif m>=960 and pos[k]+1<len(f): e[pos[k]+1]=1
    return e
def ap(e,k=1.5,fr=14):
    o=[]
    for q in (k,1):
        m=np.where(e,q,1); a=np.round(6*np.minimum(w*np.where(ret<-.02,0,1)*m,2)); b=np.round(6*np.minimum(w*np.where(ret<-.01,0,1)*m,2)); x1,x2=Co[:,-1],Cr[:,-1]
        o.append((a*(x1-7*(x1!=0)*fr/14)+b*(x2-7*(x2!=0)*fr/14))/6)
    return o[0]-o[1]
T=lambda y:f'{y.mean():+.2f} (t {y.mean()/y.std(ddof=1)*len(y)**.5:+.2f})'
B='NVDA MSFT AAPL AMZN GOOGL META AVGO TSLA NFLX COST AMD PLTR ASML ADBE'.split(); E='AAPL MSFT GOOGL AMZN META INTC CSCO QCOM ORCL'.split(); par=((v>=.0092)&(v<=.0201)).values; print('días parecidos',par.sum())
for n,e in (('bot',cal(B)),('bot sin ASML',cal(B,('ASML',))),('época',cal(E)),('solo AAPL MSFT GOOGL AMZN META',cal(E[:5]))): y=ap(e); print(f'{n:32s} días {e.sum()} | parecidos {T(y[par])} | todo {T(y)}')
e=cal(B); y=ap(e); a=pd.Series(y,f); print('por año',a.groupby(a.index.year).sum().round(0).to_dict()); z=y[par]; print('IC95 parecidos',round(z.mean()-1.96*z.std()/len(z)**.5,2),round(z.mean()+1.96*z.std()/len(z)**.5,2))
# auditoría de AUDIT_004: los reportes vienen en racimos; azar que conserva los racimos = correr el calendario entero N sesiones
for n,L in (('bot',B),('época',E)):
    e=cal(L); r=ap(e)[par].mean(); z=np.array([ap(np.roll(e,k))[par].mean() for k in range(5,len(f)-5)]); print(f'percentil con racimos, lista {n}: {(z<r).mean():.0%} (promedio {z.mean():+.2f})')
