# Segundo simulador, escrito desde cero (una cuenta = función; dinero en US$ de hoy). Compara con p.c en un plan.
import numpy as np,sys
D=np.fromfile(sys.argv[1]); K0=int(sys.argv[2]); PEN=float(sys.argv[3]); S,NM,TH,KA=4172.,1,10000.,0.; ANTES=(3,3,3,0.); LUEGO=(6,6,3,.05); z1,z2,z3,buf=ANTES; R=int(sys.argv[4])
T=78; N=len(D)//(4*T+3); co,wo,cr,wr=[D[i*N*T:(i+1)*N*T].reshape(N,T)[K0:] for i in range(4)]; mo,mr,px=D[4*N*T:].reshape(3,N)[:,K0:]; n=len(mo); fr=np.arange(1,T+1)/T
rng=np.random.default_rng(11); g=1.716**(1/1260); res=[]
def nueva(b=0,dias=0,vieja=False): return dict(fase=1,b=b,dias=dias,pausa=0,vieja=vieja,esc=1.0,rep=.8,cob=False,ciclo=0,dv=0,gan=0,nc=0)
def jornada(a,k,cap):
    if a['pausa']>0: a['pausa']-=1; return 0,False
    fond=a['fase']==3; C=1e5*(a['esc'] if fond else 1); obj=None if fond else C*(.10 if a['fase']==1 else .05); lista=(not fond) and a['b']>=obj
    if lista: x,y=float(mo[k]>0),float(mr[k]>0); u=(x+y)/2
    else:
        u=6 if (a['vieja'] and a['fase']==1) else (z1,z2,z3)[a['fase']-1]; u*=a['esc'] if fond else 1; mx=np.floor(.85*C*15/(2*px[k])); x=max(1,np.rint(u*mo[k])) if mo[k]>0 else 0; y=min(max(1,np.rint(u*mr[k])),max(mx-x,0)) if mr[k]>0 else 0
    cu=x*co[k]+y*cr[k]-PEN*u*fr; mi=x*wo[k]+y*wr[k]-PEN*u*fr; libre=min(.05*C,a['b']+.10*C); lim=libre-max(.004*C,60*(x+y)); gan=0.; muere=False; activo=((x>0 and co[k,-1]!=0) or (y>0 and cr[k,-1]!=0)) and lim>0
    if activo:
        tope=np.inf if (fond or lista) else max(obj-a['b'],100); i=np.flatnonzero((mi<=-lim)|(cu>=tope)); gan=cu[-1]
        if i.size:
            i=i[0]
            if mi[i]<=-libre: muere=True
            elif mi[i]<=-lim: gan=max(-lim-4*(x+y),-libre)
            else: gan=cu[i]
        a['dias']+=1
    if muere or a['b']+gan+.10*C<(.008 if fond else .02)*C: return 0,True
    a['b']+=gan
    if not fond:
        if a['b']>=obj and a['dias']>=4: a.update(fase=a['fase']+1,b=0.,dias=0,pausa=2 if a['fase']==1 else 5,ciclo=0)
        return 0,False
    a['ciclo']+=1; a['dv']+=1; a['gan']+=gan; p=0.
    if a['ciclo']>=21 and a['b']-buf*C>100: r=a['b']-buf*C; p=a['rep']*r+(0 if a['cob'] else 590); a['cob']=True; a['b']-=r; a['ciclo']=0; a['nc']+=1
    if a['dv']>=84 and a['gan']>=.1*C and a['nc']>=2 and a['b']>=0:
        if cap+25000<=2e6: a['esc']+=.25; a['rep']=.9
        a['dv']=0;a['gan']=0;a['nc']=0
    return p,False
for r in range(R):
    z1,z2,z3,buf=ANTES; cu=[nueva(3314.52,13,True)]; exc=0.; piso=-S; llave=False; k=rng.integers(n)     # exc = riqueza en dólares de hoy menos 10,000
    for t in range(1260):
        if t: k=rng.integers(n) if rng.random()<1/25 else (k+1)%n
        f=g**(t+1); cap=sum(1e5*(a['esc'] if a['fase']==3 else 1) for a in cu); viv=[]
        for a in cu:
            p,m=jornada(a,k,cap); exc+=p*.99*.75/f
            if not m: viv.append(a)
        cu=viv
        if t>=100 and cu: exc-=17/21/f
        if exc>=TH and not llave: llave=True; z1,z2,z3,buf=LUEGO
        if llave and exc>0: piso=max(piso,KA*exc)
        while len(cu)<(4 if llave else NM) and exc-590/f>=piso: exc-=590/f; cu.append(nueva())
    res.append(exc)
e=np.array(res); print(f'independiente: F1 {np.mean((e+1e4)*1.716<9999):.3f} F2 {np.mean(e<0):.3f} mediana {np.median((e+1e4)*1.716):,.0f} ≥400k {np.mean((e+1e4)*1.716>=4e5):.3f} ({R} rutas)')
