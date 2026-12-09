"""Delta real de órdenes del futuro NQ (Databento, CME Globex) como filtro del ORB y de la zona de ruido · 9-dic-2026.

PRE-REGISTRO (congelado antes de ver datos; ver PREREGISTRO.md):
  Rasgo F = (volumen comprador agresivo − vendedor agresivo) / volumen total, acumulado desde las 9:30 NY,
            multiplicado por la dirección del trade (+ = el flujo va a favor).
            ORB: velas 0..i-1 (la ruptura ocurre dentro de la vela i → sin ver el futuro).
            Ruido: velas 0..i (entra al cierre de la vela i).
  Base: reglas del bot (BE $150, sacudida 0.6%, sin ORB en Fed, escalera, stop 1%, filtro de caída), sin las demás capas.
        Costo $3 (ORB) y $4 (ruido) por MNQ.
  V1 = no tomar trades con F < 0 · V2 = mitad de tamaño con F < 0.
  ACEPTA una variante solo si: t de la diferencia diaria ≥ 2.5 en 2019–26, mejora en 2019–22 Y en 2023–26,
  y no empeora 2011–18 (si se bajó). 4 pruebas en total (2 variantes × 2 estrategias); no se agregan más.

Modos:  cotizar (no gasta) · bajar (gasta hasta TOPE_USD, reanudable) · estudiar (sin red).
Los datos crudos NO se suben al repo (licencia de CME/Databento): solo se guarda la agregación en la caché de Actions
y el resultado (estadísticas) en RESULTADO.md."""
import os, sys, glob, time, numpy as np, pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
CACHE = os.environ.get('CACHE_DELTA', os.path.join(RAIZ, 'cache_delta'))
DATASET, SIMBOLO, SCHEMA = 'GLBX.MDP3', 'NQ.v.0', 'trades'
NY = 'America/New_York'
PERIODOS = {'2019_2026': os.path.join(RAIZ, 'historia_nas_dukascopy.csv'),
            '2011_2018': os.path.join(RAIZ, 'extra', 'nsx_m5_2011_2018.csv')}

def dias(periodo):
    d = pd.read_csv(PERIODOS[periodo], usecols=['ny'], parse_dates=['ny'])
    return sorted(set(d.ny.dt.date))

def ventana(d):
    a = pd.Timestamp(f'{d} 09:30', tz=NY).tz_convert('UTC'); b = pd.Timestamp(f'{d} 16:00', tz=NY).tz_convert('UTC')
    return a.isoformat(), b.isoformat()

def cliente():
    import databento as db
    k = os.environ.get('DATABENTO_API_KEY', '')
    if not k: sys.exit('Falta el secreto DATABENTO_API_KEY')
    return db.Historical(k)

def cotizar(periodos):
    c = cliente(); tot = 0.0; out = []
    for p in periodos:
        ds = dias(p); s = 0.0
        for n, d in enumerate(ds):
            a, b = ventana(d)
            for intento in range(5):
                try: s += c.metadata.get_cost(dataset=DATASET, symbols=[SIMBOLO], stype_in='continuous', schema=SCHEMA, start=a, end=b); break
                except Exception as e: print('reintento', d, e); time.sleep(5*(intento+1))
            if n % 250 == 0: print(f'{p}: {n}/{len(ds)} días, ${s:,.2f} hasta ahora', flush=True)
        out.append(f'| {p} | {len(ds)} días | ${s:,.2f} |'); tot += s
    txt = '\n'.join(['| Periodo | Días | Costo |', '|---|---|---|'] + out + [f'| **Total** | | **${tot:,.2f}** |',
                     '', 'Databento da $125 de crédito a cuentas nuevas. Si el total pasa de ahí, se cobra a la tarjeta.'])
    print(txt); return txt

def agregar(df, d):
    ts = (df['ts_event'] if 'ts_event' in df.columns else df.index.to_series())
    ts = pd.to_datetime(ts, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    x = pd.DataFrame({'bar': ts.dt.floor('5min').values, 'side': df['side'].astype(str).values,
                      'size': df['size'].astype(float).values, 'price': df['price'].astype(float).values})
    x['buy'] = np.where(x.side == 'B', x['size'], 0.0); x['sell'] = np.where(x.side == 'A', x['size'], 0.0)
    g = x.groupby('bar').agg(buy=('buy', 'sum'), sell=('sell', 'sum'), vol=('size', 'sum'), last=('price', 'last'))
    return g[(g.index.time >= pd.Timestamp('09:30').time()) & (g.index.time < pd.Timestamp('16:00').time())]

def bajar(periodos, tope):
    c = cliente(); gastado = 0.0; os.makedirs(CACHE, exist_ok=True); t0 = time.time()
    for p in periodos:
        for d in dias(p):
            f = os.path.join(CACHE, f'{d}.csv.gz')
            if os.path.exists(f): continue
            if time.time()-t0 > 5.3*3600: print('Se acaba el tiempo del runner: vuelve a correr «bajar» y sigue donde quedó.'); return
            a, b = ventana(d)
            costo = c.metadata.get_cost(dataset=DATASET, symbols=[SIMBOLO], stype_in='continuous', schema=SCHEMA, start=a, end=b)
            if gastado + costo > tope: print(f'Tope alcanzado (${gastado:,.2f} de ${tope:,.2f}). Se detiene en {d}.'); return
            for intento in range(5):
                try:
                    df = c.timeseries.get_range(dataset=DATASET, symbols=[SIMBOLO], stype_in='continuous', schema=SCHEMA, start=a, end=b).to_df()
                    break
                except Exception as e: print('reintento', d, e); time.sleep(10*(intento+1))
            else: print('falla', d); continue
            gastado += costo
            (agregar(df, d) if len(df) else pd.DataFrame(columns=['buy', 'sell', 'vol', 'last'])).to_csv(f)
            if d.day == 1: print(f'{d}: gastado ${gastado:,.2f}', flush=True)
    print(f'Listo. Gastado en esta corrida: ${gastado:,.2f}')

# ---------------- estudio ----------------
def cargar_bot(arch):
    os.chdir(os.path.join(RAIZ, 'investigacion', 'scripts')); sys.path.insert(0, os.getcwd()); os.environ['ARCH'] = arch
    src = open('reglas.py').read().split("W = pd.read_pickle")[0].replace("os.environ['ARCH'] = 'historia_nas_dukascopy.csv'", "")
    G = {}; exec(src, G); return G

def delta_dia(d):
    f = os.path.join(CACHE, f'{d}.csv.gz')
    if not os.path.exists(f): return None
    x = pd.read_csv(f, parse_dates=['bar']).set_index('bar')
    if x.empty or x.vol.sum() <= 0: return None
    idx = pd.date_range(pd.Timestamp(f'{d} 09:30'), pd.Timestamp(f'{d} 15:55'), freq='5min')
    x = x.reindex(idx).fillna({'buy': 0, 'sell': 0, 'vol': 0})
    return x

def F(x, hasta, s):                                  # flujo acumulado 9:30..vela «hasta» (incluida), a favor del trade
    if hasta < 0: return 0.0
    b, v = x.buy.values[:hasta+1].sum(), x.sell.values[:hasta+1].sum(); t = x.vol.values[:hasta+1].sum()
    return s*(b-v)/t if t > 0 else 0.0

def estudiar(periodo, escala=1.0):
    arch = PERIODOS[periodo]
    if escala != 1.0:
        tmp = os.path.join(CACHE, f'_precio_{periodo}.csv'); d = pd.read_csv(arch)
        for col in ('open', 'high', 'low', 'close'): d[col] *= escala
        d.to_csv(tmp, index=False); arch = tmp
    G = cargar_bot(arch); arr, K, FOMC, USD = G['arr'], G['K'], G['FOMC'], G['USD']
    filas = []; corr = []; con = []
    for k in K:
        g = arr[k]; x = delta_dia(g.d)
        if x is None: continue
        con.append(pd.Timestamp(g.d))
        r1 = arr[k-1].c[-1]/arr[k-2].c[-1]-1
        if len(x) == len(g.c):
            a = np.diff(np.log(x['last'].ffill().bfill().values)); b = np.diff(np.log(g.c))
            if np.isfinite(a).all() and a.std() > 0: corr.append(np.corrcoef(a, b)[0, 1])
        if not (pd.Timestamp(g.d) in FOMC or r1 < -0.02):
            for s, e, xx, i, j in G['orb_x'](g):
                filas.append(('orb', g.d, s*(xx-e)*USD-3, F(x, i-1, s)))
        if not r1 < -0.01:
            hist = [np.abs(arr[j].c/arr[j].o[0]-1) for j in range(k-14, k)]
            for s, e, xx, i, j in G['ruido_x'](g, hist, arr[k-1].c[-1], True, 0.01):
                filas.append(('ruido', g.d, s*(xx-e)*USD-4, F(x, i, s)))
    T = pd.DataFrame(filas, columns=['est', 'd', 'pnl', 'f']); T['d'] = pd.to_datetime(T.d)
    T.attrs['dias'] = pd.DatetimeIndex(con)
    return T, (np.median(corr) if corr else float('nan'))

def tstat(x): return x.mean()/x.std(ddof=1)*np.sqrt(len(x)) if len(x) > 2 and x.std() > 0 else 0.0

def reporte(T, periodo, corr):
    L = [f'### {periodo}', f'Control de datos: correlación mediana de retornos de 5 min NQ (Databento) vs precio del backtest = **{corr:.2f}** '
         '(si es < 0.8 el resultado no vale: horas o contrato desalineados).', '']
    L += ['| Estrategia | Trades | F<0 (%) | $/trade F≥0 | $/trade F<0 |', '|---|---|---|---|---|']
    for est in ('orb', 'ruido'):
        t = T[T.est == est]
        if t.empty: continue
        L.append(f'| {est} | {len(t)} | {100*(t.f < 0).mean():.0f}% | {t.pnl[t.f >= 0].mean():.1f} | {t.pnl[t.f < 0].mean():.1f} |')
    L += ['', 'Quintiles de F (de más en contra a más a favor), $/trade:', '']
    for est in ('orb', 'ruido'):
        t = T[T.est == est]
        if len(t) < 50: continue
        q = pd.qcut(t.f.rank(method='first'), 5, labels=False)
        L.append(f'- {est}: ' + ' · '.join(f'{t.pnl[q == i].mean():.1f}' for i in range(5)))
    L += ['', '| Variante | Δ $/día (t) | Δ 1.ª mitad | Δ 2.ª mitad |', '|---|---|---|---|']
    dias_ = T.attrs['dias']; mitad = dias_[len(dias_)//2]
    res = {}
    for est in ('orb', 'ruido'):
        t = T[T.est == est]
        base = t.groupby('d').pnl.sum().reindex(dias_, fill_value=0)
        for nom, w in (('V1 saltar en contra', 0.0), ('V2 mitad en contra', 0.5)):
            v = (t.pnl*np.where(t.f < 0, w, 1.0)).groupby(t.d).sum().reindex(dias_, fill_value=0)
            dif = v-base; h1 = dif.index < mitad
            res[(est, nom)] = (dif.mean(), tstat(dif.values), dif[h1].mean(), dif[~h1].mean())
            L.append(f'| {est} · {nom} | {dif.mean():+.2f} ({tstat(dif.values):+.2f}) | {dif[h1].mean():+.2f} | {dif[~h1].mean():+.2f} |')
    return '\n'.join(L), res

def main():
    modo = os.environ.get('MODO', 'cotizar'); periodos = os.environ.get('PERIODOS', '2019_2026,2011_2018').split(',')
    tope = float(os.environ.get('TOPE_USD', '0') or 0); out = []
    if modo == 'cotizar': out.append('## Cotización Databento (NQ, trades, 9:30–16:00 NY)\n\n' + cotizar(periodos))
    elif modo == 'bajar': bajar(periodos, tope)
    if modo in ('bajar', 'estudiar'):
        res = {}
        for p in periodos:
            T, corr = estudiar(p, 3.0 if p == '2011_2018' else 1.0)
            if T.empty: out.append(f'### {p}\nSin datos de delta todavía.'); continue
            txt, r = reporte(T, p, corr); out.append(txt); res[p] = (r, corr)
        if '2019_2026' in res:
            r, corr = res['2019_2026']; v = ['', '## Veredicto (criterio congelado)']
            for key, (m, t, a, b) in r.items():
                otro = res.get('2011_2018', ({}, 0))[0].get(key)
                ok = corr >= 0.8 and t >= 2.5 and a > 0 and b > 0 and (otro is None or otro[0] >= 0)
                v.append(f'- {key[0]} · {key[1]}: {"✅ ACEPTA" if ok else "❌ no"}')
            out.append('\n'.join(v))
    texto = '\n\n'.join(out)
    if texto:
        print(texto)
        with open(os.path.join(AQUI, 'RESULTADO.md'), 'w', encoding='utf-8') as f: f.write(f'# Delta NQ — {modo} ({pd.Timestamp.now(tz=NY):%Y-%m-%d %H:%M} NY)\n\n' + texto + '\n')
        if os.environ.get('GITHUB_STEP_SUMMARY'): open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write(texto + '\n')

if __name__ == '__main__': main()
