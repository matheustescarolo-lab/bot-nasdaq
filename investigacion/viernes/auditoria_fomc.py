"""Auditoría de D8 (pre-FOMC NQ) y D7: eventos, control, fuga de información, fuera de muestra 2011-18 con fechas de federalreserve.gov."""
from grupos import *
F19 = [f for f in fomc() if f <= pd.Timestamp('2026-11-13')]
# 2011-2018: último día de cada reunión programada (federalreserve.gov/monetarypolicy/fomchistoricalYYYY.htm; sin llamadas ni reuniones no programadas)
F11 = pd.to_datetime("""2011-01-26 2011-03-15 2011-04-27 2011-06-22 2011-08-09 2011-09-21 2011-11-02 2011-12-13
2012-01-25 2012-03-13 2012-04-25 2012-06-20 2012-08-01 2012-09-13 2012-10-24 2012-12-12
2013-01-30 2013-03-20 2013-05-01 2013-06-19 2013-07-31 2013-09-18 2013-10-30 2013-12-18
2014-01-29 2014-03-19 2014-04-30 2014-06-18 2014-07-30 2014-09-17 2014-10-29 2014-12-17
2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16
2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19""".split())
us = dias_eeuu()
def evento(m, f, salida):
    k = us.searchsorted(f)
    if k == 0 or k >= len(us) or us[k] != f: return np.nan
    prev = us[k-1]
    if m == 'nq': a = px_local('nq', [prev], '16:00')[0]
    else: a = px_local('spx', [prev], '14:00')[0]
    b = px_local(m, [f], salida)[0]
    return (b/a-1)*1e4
def bloque(m, F, salida_fn, nombre):
    r = pd.Series({f: evento(m, f, salida_fn(f)) for f in F}).dropna()
    c = COSTO[m]/100*1e4; sw = SWAP*1e4
    net = r - c - sw
    t = net.mean()/net.std()*np.sqrt(len(net))
    print(f'{nombre}: n {len(r)}  bruto {r.mean():.1f} bp/evento  mediana {r.median():.1f}  positivos {(r>0).mean():.0%}  neto {net.mean():.1f}  t(eventos) {t:.2f}')
    return r
sal = lambda f: '14:00'
sal_11 = lambda f: '12:00' if f.year <= 2012 else '14:00'
print('== 2019-26 (muestra de la prueba)')
r_nq = bloque('nq', F19, sal, 'NQ  cierre→14:00')
bloque('nq', F19, lambda f: '13:55', 'NQ  cierre→13:55 (sin riesgo de fuga)')
bloque('nq', F19, lambda f: '13:30', 'NQ  cierre→13:30')
bloque('spx', F19, sal, 'S&P 14:00→14:00')
print('   por año NQ:', r_nq.groupby(r_nq.index.year).mean().round(1).to_dict())
print('   5 mejores eventos:', r_nq.sort_values().tail(5).round(0).to_dict())
print('   sin los 3 mejores: media', round(r_nq.sort_values().iloc[:-3].mean(),1))
print('== 2011-18 (fuera de muestra; fechas de la Fed; 2011-12 salida 12:00 porque había anuncios a las 12:30)')
r11 = bloque('nq', F11, sal_11, 'NQ  cierre→14:00/12:00')
bloque('spx', F11, sal_11, 'S&P 14:00→14:00/12:00')
print('   por año NQ:', r11.groupby(r11.index.year).mean().round(1).to_dict())
# Control: mismo horario en días que no son FOMC (¿es la Fed o es la deriva general de la noche + mañana?)
for a_, b_, F in (('2011','2018',F11), ('2019','2026',F19)):
    d = us[(us >= a_) & (us <= b_ + '-12-31')]
    prev = d[:-1]; dd = d[1:]
    x = pd.Series((px_local('nq', dd, '14:00')/px_local('nq', prev, '16:00') - 1)*1e4, index=dd).dropna()
    ctl = x[~x.index.isin(F)]
    print(f'Control NQ {a_}-{b_} (todos los días no FOMC, cierre→14:00): {ctl.mean():.1f} bp/día  t {ctl.mean()/ctl.std()*np.sqrt(len(ctl)):.2f}  n {len(ctl)}')
