import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/r20/ev.py').read())
g=pd.read_csv('/home/claude/bot-nasdaq/reportes_gigantes.csv'); print(g.columns.tolist(),len(g)); c=[x for x in g.columns if 'fecha' in x.lower() or 'date' in x.lower()][0]
nas=dia.shift(); real=orb*(nas>=-2)+ru*(nas>=-1); ay=Rr.nvda.shift().abs()>=5
s=[x for x in g.columns if g[x].astype(str).eq('NVDA').any()][0]; nf=pd.DatetimeIndex(pd.to_datetime(g[c][g[s]=='NVDA'].astype(str).str[:10])).normalize()
rep=pd.Series(I.isin(nf),I); rep2=(rep|rep.shift().fillna(False)|rep.shift(2).fillna(False)).astype(bool)
print('NVDA reportes',len(nf)); comp('T3 bot sin filtro',ay,bot); comp('T3 bot CON filtro de caída (el real)',ay,real); comp('T3 con filtro, sin días de reporte Nvidia',ay&~rep2,real); comp('Nvidia -5% ayer, con filtro',Rr.nvda.shift()<=-5,real); comp('Nvidia ±4% ayer, con filtro',Rr.nvda.shift().abs()>=4,real)
for n,e,y in (('T10',isin('FOMC').shift().fillna(False),real),('T7',(G.abs()>=3).sum(axis=1)>=5,real),('T1',gap.abs()>=1,real),('T12',sub,real)): comp(n+' con filtro',e,y,n=='T12',w13 if n=='T12' else W)
print('efecto del filtro $/día',(real-bot)[W].mean().round(1),'| días Nvidia', (real-bot)[W&ay.values].mean().round(1))
