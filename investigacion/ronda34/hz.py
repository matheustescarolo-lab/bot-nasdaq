from corre import *
H=dict(B0=5017.52,ND=14)
for n,e in (('tests',dict(MU=55,SD=0)),('mitad',dict(MU=28,SD=0)),('mal',dict(MU=0,SD=0)),('sorteada',{})):
    for hz in (0,.02,.1):
        if hz==.02 and n!='sorteada': continue
        d=junta(R=20000,sem=(404,505),**{**H,**e,'HZ':hz}); d['neto']=d.inc-d.tx; f=d[d.y==4]; r=res(d)
        print(n,'HZ',hz,'neto',d.groupby('y').neto.median().round(-2).tolist(),'cap %.0f P200 %.1f sin %.1f'%(r['cap'],r['P200'],r['sin']),'m1 %.1f m3 %.1f (%.0f%%)'%(f.m1[f.m1>=0].median(),f.m3[f.m3>=0].median(),100*(f.m3>=0).mean()),'bolsillo %.0f retos %.0f quem %.0f'%((1e4-f.mn.clip(lower=0)).median(),d.groupby('id').ret.sum().median(),d.groupby('id').quem.sum().median()),flush=True)
