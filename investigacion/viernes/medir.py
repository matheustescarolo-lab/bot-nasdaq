# Costo de no abrir en viernes/vísperas de feriado desde la hora de corte. Motor: motor2.py (ronda 13) + capas activas de reglas.py
# ESTUDIO = carpeta con investigacion/scripts y los pickles regenerados (ver investigacion/congelado/MANIFIESTO.md)
import sys,os,re,io,contextlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from motor2 import *
AQUI=os.path.dirname(os.path.abspath(__file__)); E=os.environ.get('ESTUDIO','/tmp/estudio'); R=os.environ.get('REPO',os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')))
sys.path.append(E); os.chdir(E)
with contextlib.redirect_stdout(io.StringIO()): import reglas as RG
cal=open(f'{R}/investigacion/scripts/calendario.py').read(); F=set(pd.to_datetime(re.search(r'FOMC="""(.*?)"""',cal,re.S).group(1).split()))
def correr(D,F,ini,MO,MR):
    ds=[pd.Timestamp(d[0]) for d in D]; o=[]
    for j,k in enumerate(range(ini,len(D))):
        d,m,op,h,l,c,v=D[k]; pv=D[k-1][5][-1]; q=27500/pv; op,h,l,c=op*q,h*q,l*q,c*q
        # víspera: el siguiente día natural no hay sesión en los datos (fin de semana o feriado)
        sig=ds[k+1] if k+1<len(ds) else ds[k]+pd.Timedelta(days=1); vis=(sig-ds[k]).days>1
        t=None if d in F else orb2(m,op,h,l,c,'tv')
        for e,T,w,cost in (('orb',[t] if t else [],MO[j],3),('ruido',ruido2(m,op,h,l,c,v,sigma(D,k),pv*q,'tv'),MR[j],4)):
            for s,en,x,a,b in T: o.append((ds[k],e,vis,570+5*(a+(e=='ruido')),w*(s*(x-en)*2-cost),w,en))
    return pd.DataFrame(o,columns='f e vis min usd w en'.split()),pd.DatetimeIndex(ds[ini:])
D=dias(f'{R}/historia_nas_dukascopy.csv'); MO,MR=RG.pesos(('cot','r9','nfp','pay')); A,fa=correr(D,F,20,MO,MR)
B=dias(f'{R}/extra/nsx_m5_2011_2018.csv'); vol=pd.Series([(h.max()-l.min())/c[-1] for _,_,o,h,l,c,_ in B]).rolling(14).mean(); w=(vol.rolling(250,min_periods=80).median()/vol).clip(.5,1.5).shift(1).values[95:]; ret=pd.Series([b[5][-1] for b in B]).pct_change().shift(1).values[95:]
N,fn=correr(B,set(pd.to_datetime(open(AQUI+'/fomc_2011_2018.txt').read().split())),95,np.where(ret<-.02,0,w),np.where(ret<-.01,0,w))
for nm,T,f in (('2019-26',A,fa),('2011-18',N,fn)):
    T=T[T.w>0]; print(nm,'días',len(f),'vísperas',T[T.vis].f.nunique(),'| bot $/día',round(T.usd.sum()/len(f),2),'| operaciones',len(T))
    for c in (840,885,895,900):
        q=T[T.vis&(T['min']>=c)]; x=-q.groupby('f').usd.sum().reindex(f).fillna(0); t=x.mean()/x.std()*len(x)**.5 if x.std()>0 else 0
        print(f'  corte {c//60}:{c%60:02d} quita {len(q):3d} operaciones ({(q.e=="orb").sum()} del rango) | efecto {x.mean():+.2f} $/día por MNQ (t {t:+.2f}) | mitades {x[:len(x)//2].mean():+.2f} {x[len(x)//2:].mean():+.2f} | 2025-26 {x[x.index>="2025"].mean():+.2f}')
