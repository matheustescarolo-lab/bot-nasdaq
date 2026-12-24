# segundo simulador desde cero: camino barra a barra de UNA cuenta, con libro de caja detallado
import numpy as np,sys
D=np.fromfile('/home/claude/r17/'+sys.argv[1]+'.bin'); K=int(sys.argv[2]); PEN=float(sys.argv[3]); E_,F_=float(sys.argv[4]),float(sys.argv[5]); T=78; N=len(D)//(4*T+3)
A=[D[i*N*T:(i+1)*N*T].reshape(N,T)[K:] for i in range(4)]; mo,mr=D[4*N*T:4*N*T+N][K:],D[4*N*T+N:4*N*T+2*N][K:]; n=len(mo); rng=np.random.default_rng(3); R=[]; det={'exam_dias':[], 'examenes':0,'aprob':0,'cobros':[],'vida':[]}
for r in range(700):
    caja=-49; saldo=0;piso=-2000;mejor=0;dias=0;fond=False;verdes=0;pag=False;ini=0;k=rng.integers(n);det['examenes']+=1
    for t in range(252):
        if t: k=rng.integers(n) if rng.random()<1/25 else (k+1)%n
        u=F_ if fond else E_; x=max(1,np.rint(u*mo[k])) if mo[k]>0 else 0; y=max(1,np.rint(u*mr[k])) if mr[k]>0 else 0
        opero=(x and A[0][k,-1]!=0) or (y and A[2][k,-1]!=0); gan=0;muerto=False
        if opero:
            falta=max(3000,mejor/.55)-saldo; techo=np.inf if fond else min(1600,max(falta,50)); aire=saldo-piso; corte=aire-20*(x+y)
            if corte<=0: muerto=True
            else:
                gan=x*A[0][k,-1]+y*A[2][k,-1]-PEN*u
                for i in range(T):
                    p=PEN*u*(i+1)/T; bajo=x*A[1][k,i]+y*A[3][k,i]-p; cierre=x*A[0][k,i]+y*A[2][k,i]-p
                    if bajo<=-aire: muerto=True;break
                    if bajo<=-corte: gan=-corte;break
                    if cierre>=techo: gan=cierre;break
                dias+=1
        if not muerto:
            saldo+=gan; mejor=max(mejor,gan)
            if not pag: piso=max(piso,min(0,saldo-2000))
            muerto=saldo-piso<150
        if muerto: det['vida'].append((fond,t-ini)); caja-=49; det['examenes']+=1; saldo=0;piso=-2000;mejor=0;dias=0;fond=False;verdes=0;pag=False;ini=t
        elif not fond and saldo>=max(3000,mejor/.55) and dias>=2: fond=True;caja-=149;det['aprob']+=1;det['exam_dias'].append(t-ini);saldo=0;piso=-2000;verdes=0;pag=False;ini=t
        elif fond:
            verdes+=gan>=150
            if verdes>=5 and saldo>=250: p=min(.5*saldo,2000);saldo-=p;caja+=.9*p;det['cobros'].append(p);pag=True;piso=0;verdes=0
        if t%21==20: caja-=29+(0 if fond or t==251 else 49)
    R.append(caja)
R=np.array(R); v=det['vida']; print(sys.argv[1:],'mediana',round(np.median(R)),'media',round(R.mean()),f'pierde {(R<0).mean():.0%}','aprueba',f"{det['aprob']/det['examenes']:.0%}",'días para aprobar',np.mean(det['exam_dias']).round(1),'cobros/año',round(len(det['cobros'])/700,1),'cobro medio',round(np.mean(det['cobros'])),'examenes/año',round(det['examenes']/700,1))
