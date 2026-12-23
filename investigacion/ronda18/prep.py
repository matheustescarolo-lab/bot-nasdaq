import sys,itertools,struct; sys.path.insert(0,'/home/claude/r13')
from motor2 import *
import subprocess
R0='/home/claude/wt-r18'
F=set(pd.to_datetime(re.search(r'FOMC="""(.*?)"""',open(f'{R0}/investigacion/scripts/calendario.py').read(),re.S).group(1).split()))
def bina(D,p):
    with open(p,'wb') as f:
        f.write(struct.pack('i',len(D)))
        for d,m,o,h,l,c,v in D: n=min(len(m),80); f.write(struct.pack('ii',n,int(d in F))); f.write(np.column_stack([m,o,h,l,c,v])[:n].astype('f8').tobytes())
D=dias(f'{R0}/historia_nas_dukascopy.csv'); T=dias(f'{R0}/historia_ustec_m5.csv'); bina(D,'duk.bin'); bina(T,'tick.bin'); pd.Series([d[0] for d in D]).to_pickle('f_duk.pkl'); pd.Series([d[0] for d in T]).to_pickle('f_tick.pkl'); print(len(D),D[-1][0],len(T),T[0][0],T[-1][0])
rng=np.random.default_rng(18)
def muestra(E,base,n):
    N=np.prod([len(x) for x in E]); i=rng.choice(N,min(n,N),replace=False); U=np.array(np.unravel_index(i,[len(x) for x in E])).T; K=np.array([[E[j][u] for j,u in enumerate(r)] for r in U],float); return np.vstack([[base],K]),N
A,na=muestra([[5,10,15,20,30,45,60,90],[0,1,2,3],[1,.5,.25],[0,75,150,300,600],[0,1,2,3],[720,840,955],[690,780,950],[.006,0],[0,1,2,3]],[30,0,1,150,0,955,955,.006,0],20000)
B,nb=muestra([[.5,.7,.85,1,1.15,1.3,1.6],[5,10,15,30,60],range(6),[0,1,2,3],[0,1],[0,100,200,400],[.005,.01,0],[600,660,720],[840,930],[0,1,2,3]],[1,30,2,0,1,200,.01,600,950,0],20000)
C=np.array([(a,b,u,s,d,f) for a in (600,630,660,690,720,780,840,900,930) for b in (720,780,840,900,955) if b>a+20 for u in (0,.5,1) for s in (1,-1) for d in (0,1,2) for f in range(4)],float); print('espacio A',na,'B',nb,'C',len(C))
for n,K in (('A',A),('B',B),('C',C)):
    K.tofile(n+'.cfg'); np.save(n+'_cfg.npy',K)
    for s in ('duk','tick'): subprocess.run(['./g',s+'.bin',n+'.cfg',n,f'{n}_{s}.f4'],check=True)
# control contra el motor en Python
a=np.fromfile('A_duk.f4','f4').reshape(-1,len(D))[0]; b=np.fromfile('B_duk.f4','f4').reshape(-1,len(D))[0]; pa=[];pb=[]
for k in range(60,len(D)):
    d,m,o,h,l,c,v=D[k]; t=None if d in F else orb2(m,o,h,l,c,'tv'); pa.append(0 if t is None else t[0]*(t[2]-t[1])*2-10); pb.append(sum(s*(x-e)*2-11 for s,e,x,_,_ in ruido2(m,o,h,l,c,v,sigma(D,k),D[k-1][5][-1],'tv')))
pa,pb=np.array(pa),np.array(pb); print('control A: días distintos',(abs(a[60:]-pa)>.05).sum(),'medias',a[60:].mean(),pa.mean(),'| B:',(abs(b[60:]-pb)>.05).sum(),b[60:].mean(),pb.mean(),'de',len(pa))
