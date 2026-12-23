from malla import *; import sys
W=(4172,1,'3/3/3',5000,.5); ALT=(4172,1,'3/3/3+5',5000,.5); ACT=(10000,4,'6/6/6',1000,0)
ESC.update({'H':('base',0,14),'Hm':('base',0,19.5),'X':('hoy',0,80),'Zm':('base',1476,19.5)})
def m(e,pl,R=6000,**k): x=run(e,*pl,R=R,**k); return x
def pr(n,es,pl,**k): print(f'{n:34s}',' '.join(f"{e}: F1 {(x.W<9999).mean():.1%} F2 {(x.e5<0).mean():.1%}" for e in es for x in [m(e,pl,**k)]),flush=True)
E5='RMZVN'
for n,p in (('GANADOR 1 cuenta 3/3/3',W),('igual con colchón 5%',ALT),('plan de hoy: 4 cuentas 6/6/6',ACT)): pr(n,E5,p)
pr('otra semilla',E5,W,SEED=5); pr('bloques 10',E5,W,LB=10); pr('bloques 60',E5,W,LB=60); pr('bloques 250',E5,W,LB=250); pr('banco 10% bruto',E5,W,G=1.519); pr('banco 14% bruto',E5,W,G=1.787)
pr('reto a $650',E5,W,PR=650); pr('sin la cuenta actual',E5,W,SINI=1); pr('FTMO puede cerrar 10%/año',E5,W,HZ=.10); pr('FTMO puede cerrar 25%/año',E5,W,HZ=.25)
pr('mezcla 2019-26 / media / 25-26 media',['H','Hm','Zm'],W); pr('ventaja NEGATIVA (-$22/día)',['X'],W); x=run(('base',0,14),*W,R=228,SEQ=1); print('orden real 2019-26: rutas',len(x),'F2',(x.e5<0).mean(),'mediana',x.W.median())
