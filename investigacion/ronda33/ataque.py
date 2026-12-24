from run import run,E,B
import numpy as np,subprocess,sys
E.update({'M':('hoy',0,29.1),'R14':('hoy',0,14),'Z14':('base',1476,14),'V14':('n11',0,14),'H14':('base',0,14),'H':('base',0,3)})
print('malla: mediana por tamaño (R/Z/V)')
for be in (1,2,3,4,5): print(be,[ '/'.join(f'{np.median(run(e,be,bf,2500)[:,0]):.0f}' for e in 'RZV') for bf in (1,2,3)])
for be,bf in ((4,2),(3,1)): print(be,bf,{e:(round(np.median(x[:,0])),f'{(x[:,0]<0).mean():.0%}',round(x[:,2].mean())) for e in ('R','Z','V','R14','Z14','V14','H','H14','M','N') for x in [run(e,be,bf,3000)]})
