"""Motor independiente (auditoría 22-dic). Escrito desde las reglas documentadas, sin importar código del proyecto."""
import numpy as np, pandas as pd, re
R='/home/claude/bot-nasdaq'
def dias(path):
    x=pd.read_csv(path,parse_dates=['ny']); vc='tick_volume' if 'tick_volume' in x else 'volume'
    D=[]
    for d,g in x.groupby(x.ny.dt.normalize()):
        if len(g)>=70 and g.ny.iloc[0].strftime('%H:%M')=='09:30':
            D.append((d,g.ny.dt.hour.values*60+g.ny.dt.minute.values,g.open.values,g.high.values,g.low.values,g.close.values,g[vc].values.astype(float)))
    return D
FIN=15*60+50   # inicio de la última vela (cierra 15:55)
def salida(s,e,m,o,h,l,j,stop,tipo,mx,pes):
    """tipo 'be' (+$150→0) o 'esc' (+$200→escalones de 100 menos 100). mx = mejor avance en US$/MNQ hasta la vela anterior."""
    def piso(mx):
        if tipo=='be': return e if mx>=150 else None
        return e+s*((mx//100)*100-100)/2 if mx>=200 else None
    cand=[v for v in (stop,piso(mx)) if v is not None]
    if cand:
        st=max(cand) if s>0 else min(cand)
        if (l[j]<=st) if s>0 else (h[j]>=st): return (min(st,o[j]) if s>0 else max(st,o[j])),mx
    mx=max(mx,(h[j]-e)*2 if s>0 else (e-l[j])*2)
    if pes:                                         # peor caso: tras el máximo de la vela, el precio visita el extremo contrario en la misma vela
        p=piso(mx)
        if p is not None and ((l[j]<=p) if s>0 else (h[j]>=p)): return p,mx
    return None,mx
def orb(m,o,h,l,c,pes=False,extra=0.0):
    r=m<600; hi,lo=h[r].max(),l[r].min(); n=len(m); ult=np.where(m<=FIN)[0][-1]
    for i in np.where(m>=600)[0]:
        if i>ult: break
        up,dn=h[i]>hi+extra,l[i]<lo-extra
        if not(up or dn): continue
        if up and dn: s=1 if abs(o[i]-hi)<=abs(o[i]-lo) else -1
        else: s=1 if up else -1
        e=max(hi+extra,o[i]) if s>0 else min(lo-extra,o[i]); st=lo if s>0 else hi
        if up and dn: return s,e,st,i,i
        if (c[i]<=st) if s>0 else (c[i]>=st): return s,e,st,i,i
        if s*(c[i]/c[i-1]-1)<-0.006: return s,e,c[i],i,i
        mx=max(0,(c[i]-e)*s*2)
        for j in range(i+1,ult+1):
            x,mx=salida(s,e,m,o,h,l,j,st,'be',mx,pes)
            if x is not None: return s,e,x,i,j
            if s*(c[j]/c[j-1]-1)<-0.006: return s,e,c[j],i,j
        return s,e,c[ult],i,ult
    return None
def ruido(m,o,h,l,c,v,sig,prev,pes=False,emerg=None):
    vw=np.cumsum((h+l+c)/3*v)/np.maximum(np.cumsum(v),1); ub=max(o[0],prev)*(1+sig); lb=min(o[0],prev)*(1-sig)
    ult=np.where(m<=FIN)[0][-1]; T=[]; s=0
    for i in range(ult):
        if s and i>ie:
            st=e*(1-s*emerg) if emerg else None
            x,mx=salida(s,e,m,o,h,l,i,st,'esc',mx,pes)
            if x is not None: T.append((s,e,x,ie,i)); s=0
        t=m[i]+5
        if t<600 or t%30: continue
        if s and ((c[i]<max(ub[i],vw[i])) if s>0 else (c[i]>min(lb[i],vw[i]))):
            nuevo=1 if c[i]>ub[i] else -1 if c[i]<lb[i] else 0
            if nuevo!=s: T.append((s,e,c[i],ie,i)); s=0
        if s==0:
            s=1 if c[i]>ub[i] else -1 if c[i]<lb[i] else 0
            if s: e,ie,mx=c[i],i,0
    if s: T.append((s,e,c[ult],ie,ult))
    return T
def sigma(D,k):
    n=len(D[k][1]); out=np.empty(n)
    M=[np.abs(D[j][5]/D[j][2][0]-1) for j in range(k-14,k)]
    for i in range(n): out[i]=np.mean([a[i] if i<len(a) else a[-1] for a in M])
    return out
