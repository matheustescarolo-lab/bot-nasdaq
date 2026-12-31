"""Motor con trayectoria intravela: O→L→H→C si la vela sube, O→H→L→C si baja (modo 'tv'), o al revés ('inv'). El stop se mueve en tiempo real, como el bot en vivo."""
from motor import *
def tramo(s,e,mx,stop,tipo,puntos,be=150,esc=200,paso=100):
    """Recorre los puntos en orden; devuelve (precio de salida|None, mx)."""
    p0=puntos[0]
    for q in puntos:
        def nivel(mx):
            f=None
            if tipo=='be' and be and mx>=be: f=e
            if tipo=='esc' and esc and mx>=esc: f=e+s*((mx//paso)*paso-paso)/2
            cand=[v for v in (stop,f) if v is not None]
            return (max(cand) if s>0 else min(cand)) if cand else None
        if s*(q-p0)<0 or q is puntos[0]:                       # tramo en contra (o apertura con hueco)
            st=nivel(mx)
            if st is not None and s*(q-st)<=0: return (q if q is puntos[0] else (st if s*(p0-st)>0 else p0)),mx
        mx=max(mx,s*(q-e)*2); p0=q
    return None,mx
def pts(o,h,l,c,j,modo):
    sube=c[j]>=o[j]
    if modo=='inv': sube=not sube
    return (o[j],l[j],h[j],c[j]) if sube else (o[j],h[j],l[j],c[j])
def orb2(m,o,h,l,c,modo,be=150,extra=0.0,sac=.006):
    r=m<600; hi,lo=h[r].max(),l[r].min(); ult=np.where(m<=FIN)[0][-1]
    for i in np.where(m>=600)[0]:
        if i>ult: break
        up,dn=h[i]>hi+extra,l[i]<lo-extra
        if not(up or dn): continue
        P=pts(o,h,l,c,i,modo)
        if up and dn: s=1 if (P[1]>P[0] or o[i]>hi) and not o[i]<lo else -1
        else: s=1 if up else -1
        e=max(hi+extra,o[i]) if s>0 else min(lo-extra,o[i]); st=lo if s>0 else hi
        # resto de la vela de entrada: puntos posteriores al cruce
        cruz=next((q for q in range(4) if s*(P[q]-e)>=0),3); resto=(e,)+P[cruz:]
        x,mx=tramo(s,e,0.0,st,'be',resto,be=be)
        if x is not None: return s,e,x,i,i
        if s*(c[i]/c[i-1]-1)<-sac: return s,e,c[i],i,i
        for j in range(i+1,ult+1):
            x,mx=tramo(s,e,mx,st,'be',pts(o,h,l,c,j,modo),be=be)
            if x is not None: return s,e,x,i,j
            if s*(c[j]/c[j-1]-1)<-sac: return s,e,c[j],i,j
        return s,e,c[ult],i,ult
def ruido2(m,o,h,l,c,v,sig,prev,modo,emerg=.01,esc=200,paso=100):
    vw=np.cumsum((h+l+c)/3*v)/np.maximum(np.cumsum(v),1); ub=max(o[0],prev)*(1+sig); lb=min(o[0],prev)*(1-sig)
    ult=np.where(m<=FIN)[0][-1]; T=[]; s=0
    for i in range(ult+1):
        if s and i>ie:
            x,mx=tramo(s,e,mx,e*(1-s*emerg),'esc',pts(o,h,l,c,i,modo),esc=esc,paso=paso)
            if x is not None: T.append((s,e,x,ie,i)); s=0
        t=m[i]+5
        if i==ult: break
        if t<600 or t%30: continue
        nuevo=1 if c[i]>ub[i] else -1 if c[i]<lb[i] else 0
        if s and ((c[i]<max(ub[i],vw[i])) if s>0 else (c[i]>min(lb[i],vw[i]))) and nuevo!=s: T.append((s,e,c[i],ie,i)); s=0
        if s==0 and nuevo: s,e,ie,mx=nuevo,c[i],i,0.0
    if s: T.append((s,e,c[ult],ie,ult))
    return T
