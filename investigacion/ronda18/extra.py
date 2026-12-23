import re,sys,io,contextlib,subprocess
src=open('run.py').read(); pre=src.split("R=np.where(fd>='2025-01-01')[0]; print")[0]; exec(pre)
R=np.where(fd>='2025-01-01')[0]; T=len(R)
# (a) suerte sin castigar de más: a las versiones claramente malas (t < -2) no se les regala la media (idea de Hansen, SPA)
rng=np.random.default_rng(2); act_ok={n:(M[n][:,R]!=0).mean(1)>=.25 for n in 'ABC'}; X={}
for n in 'ABC':
    x=M[n][act_ok[n]][:,R]; m=x.mean(1,keepdims=True); tt=m/x.std(1,keepdims=True)*T**.5; X[n]=np.where(tt<-2,x,x-m)
    print(n,'versiones que ganan algo tras costos en 2025-26:',f'{(m>0).mean():.0%}','| t>2:',f'{(tt>2).mean():.1%}')
Q2={n:X[n]**2 for n in 'ABC'}; S=[]
for b in range(600):
    i=np.concatenate([(s+np.arange(10))%T for s in rng.integers(T,size=T//10+1)])[:T]; w=np.bincount(i,minlength=T).astype('f4')/T; ix={}
    for n in 'ABC': m=X[n]@w; v=Q2[n]@w-m*m; ix[n]=np.argsort(-m/np.sqrt(np.maximum(v,1e-6)))[:50]
    S.append(par(X['A'][ix['A']][:,i],X['B'][ix['B']][:,i],X['C'][ix['C']][:,i],np.arange(50),np.arange(50),np.arange(50))[3])
print('suerte (variante SPA): mediana',np.median(S).round(2),'p95',np.quantile(S,.95).round(2))
# (b) otras 2 muestras de 20,000 versiones
def cv():
    bl=np.array_split(R,4); O=[np.zeros(len(fd)),np.zeros(len(fd))]
    for q in range(4):
        tr=np.concatenate([bl[z] for z in range(4) if z!=q]); a,b,_=recetas(tr); O[0][bl[q]]=a(M)[bl[q]]; O[1][bl[q]]=b(M)[bl[q]]
    return [o[R] for o in O]
sp=open('prep.py').read(); D0=M
for seed in (101,202):
    s2=sp.replace('default_rng(18)',f'default_rng({seed})').replace("bina(D,'duk.bin'); bina(T,'tick.bin');","").replace("n+'.cfg'","n+f'_s.cfg'").replace("n+'_cfg.npy'","n+'_s_cfg.npy'").replace("for s in ('duk','tick')","for s in ('duk',)").replace("f'{n}_{s}.f4'","f'{n}_s.f4'").split('# control contra')[0]
    with contextlib.redirect_stdout(io.StringIO()): exec(s2,{})
    M={n:np.fromfile(f'{n}_s.f4','f4').reshape(-1,len(fd)) for n in 'ABC'}; o=cv(); b=act(M)[R]
    print(f'semilla {seed}:',linea('R1',o[0],b)); print('            ',linea('R2',o[1],b))
M=D0
# (c) un solo cambio a la vez
NA=['rango min','modo','stop','break even','objetivo R','salida','última entrada','sacudida','filtro']; NB=['ancho','chequeo','memoria','modo','vwap','escalera','stop','inicio','última entrada','filtro']
EA=[[5,10,15,20,45,60,90],[1,2,3],[.5,.25],[0,75,300,600],[1,2,3],[720,840],[690,780],[0],[1,2,3]]; EB=[[.5,.7,.85,1.15,1.3,1.6],[5,10,15,60],[0,1,3,4,5],[1,2,3],[0],[0,100,400],[.005,0],[660,720],[840,930],[1,2,3]]
filas=[]
for fam,E,N in (('A',EA,NA),('B',EB,NB)):
    b0=KC[fam][0]; K=[];L=[]
    for j,vs in enumerate(E):
        for v in vs: k=b0.copy();k[j]=v;K.append(k);L.append(f'{fam} {N[j]}={v:g}')
    np.array(K).tofile('u.cfg')
    for s in ('duk','tick'): subprocess.run(['./g',s+'.bin','u.cfg',fam,f'u_{s}.f4'],check=True)
    U=np.fromfile('u_duk.f4','f4').reshape(len(K),-1);V=np.fromfile('u_tick.f4','f4').reshape(len(K),-1)
    for l,u,v in zip(L,U,V):
        d=u-M[fam][0]; g=lambda a,b:d[(fd>=a)&(fd<b)&(np.arange(len(fd))>=60)]; dt=(v-MT[fam][0])[ft>='2026-11-18']
        filas.append((l,g('2019','2025').mean(),t_(g('2019','2025')) if g('2019','2025').std()>0 else 0,g('2025','2026').mean(),g('2026','2027').mean(),t_(g('2025','2027')) if g('2025','2027').std()>0 else 0,dt.mean()))
F=pd.DataFrame(filas,columns=['cambio','19-24','t','2025','2026','t 25-26','examen']); pd.set_option('display.width',150,'display.max_rows',99); print('\nUN SOLO CAMBIO: diferencia $/día contra el bot actual'); print(F.round(1).sort_values('t 25-26',ascending=False).to_string(index=False))
ok=F[(F['19-24']>0)&(F['2025']>0)&(F['2026']>0)&(F.examen>=0)]; print('\nmejoran en las cuatro ventanas:',ok.round(1).to_string(index=False),'\nde',len(F))
