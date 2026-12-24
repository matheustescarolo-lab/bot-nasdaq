import subprocess,os,io,sys,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
C='r y inc cob ret srv own tx cap na f1 fon m1 m2 m3 comp quem mn'.split(); Bi='/home/claude/r17/hoy.bin'
def uno(j):
    k0,s,R,e=j; p=subprocess.run(['./s',str(R),str(s)],capture_output=True,text=True,env={**os.environ,'BIN':Bi,'K0':str(k0),**{a:str(b) for a,b in e.items()}}); d=pd.read_csv(io.StringIO(p.stdout),sep=' ',names=C); d['id']=f'{k0}_{s}_'+d.r.astype(str); d.attrs['e']=p.stderr; return d
def junta(R=20000,sem=(6061,7072),**e):
    with ThreadPoolExecutor(2) as x: L=list(x.map(uno,[(k,s,R,e) for k in (0,1476) for s in sem]))
    d=pd.concat(L); d.attrs['e']=[q.attrs['e'].strip() for q in L]; return d
def res(d): f=d[d.y==4]; return dict(P200=100*(f.inc>=2e5).mean(),P100=100*(f.inc>=1e5).mean(),sin=100*((f.cap<590)&(f.na==0)).mean(),med=f.inc.median(),cap=f.cap.median())
if __name__=='__main__':
    d=junta(); print(d.attrs['e'][0],'|',d.attrs['e'][2]); print('control (publicado 41 / 27 / 101-103k):',{k:round(v,1) for k,v in res(d).items()})
