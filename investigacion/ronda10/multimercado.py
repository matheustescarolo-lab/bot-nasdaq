"""Ronda 10 — ORB + zona de ruido en otros mercados, con parámetros por mercado (ver PREREGISTRO.md).
Uso: python3 multimercado.py <carpeta de datos> [mercado ...]   (sin mercados: todos los que encuentre)
Cada archivo se pasa a la hora local de la bolsa según su zona (verificada con verificar_hora())."""
import sys, os, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
D = sys.argv[1] if len(sys.argv) > 1 else '.'

# mercado: (archivo, zona del archivo, zona de la bolsa, apertura, cierre, costo %, división train/test)
M = {
    'nasdaq_control': ('nsx', 'NY', 'America/New_York', '09:30', '16:00', 0.02, 2019),
    'sp500':   ('spxusd', None, 'America/New_York', '09:30', '16:00', 0.02, 2019),
    'dax':     ('grxeur', None, 'Europe/Berlin', '09:00', '17:30', 0.02, 2019),
    'cac':     ('frxeur', None, 'Europe/Paris', '09:00', '17:30', 0.02, 2019),
    'stoxx50': ('etxeur', None, 'Europe/Berlin', '09:00', '17:30', 0.02, 2019),
    'ftse':    ('ukxgbp', None, 'Europe/London', '08:00', '16:30', 0.02, 2019),
    'nikkei':  ('jpxjpy', None, 'Asia/Tokyo', '09:00', '15:00', 0.02, 2019),
    'hangseng': ('hkxhkd', None, 'Asia/Hong_Kong', '09:30', '16:00', 0.02, 2019),
    'asx200':  ('auxaud', None, 'Australia/Sydney', '10:00', '16:00', 0.02, 2019),
    'wti':     ('wtiusd', None, 'America/New_York', '09:00', '14:30', 0.04, 2019),
    'brent':   ('bcousd', None, 'America/New_York', '09:00', '14:30', 0.04, 2019),
    'plata':   ('xagusd', None, 'America/New_York', '08:25', '13:25', 0.04, 2019),
    'dolar':   ('udxusd', None, 'America/New_York', '08:20', '15:00', 0.02, 2019),
    'oro':     ('xauusd', None, 'America/New_York', '08:20', '13:30', 0.02, 2019),
    'dow':     ('m5_usa30idxusd', 'NY', 'America/New_York', '09:30', '16:00', 0.02, 2023),
    'bitcoin': ('btcusdt', 'UTC', 'America/New_York', '09:30', '16:00', 0.06, 2023),
}
ZONAS = {'EST': 'Etc/GMT+5', 'NY': 'America/New_York', 'UTC': 'UTC'}


def leer(nombre):
    pat = [f for f in glob.glob(os.path.join(D, '**', f'*{nombre}*'), recursive=True) if f.endswith(('.csv', '.csv.gz'))]
    if not pat: return None
    fr = []
    for f in sorted(pat):
        x = pd.read_csv(f); c = x.columns[0]
        x['t'] = pd.to_datetime(x[c], format='mixed'); fr.append(x[['t', 'open', 'high', 'low', 'close']])
    x = pd.concat(fr).drop_duplicates('t').sort_values('t').set_index('t')
    return x


def verificar_hora(x, zona_bolsa, apertura):
    """Para cada zona candidata: ¿en qué hora local de la bolsa cae el pico de volatilidad, en enero y en julio?"""
    r = (x.close/x.open - 1).abs(); out = {}
    for nz, z in ZONAS.items():
        loc = r.copy(); loc.index = loc.index.tz_localize(z, ambiguous='NaT', nonexistent='NaT').tz_convert(zona_bolsa); loc = loc[loc.index.notna()]
        hm = loc.index.strftime('%H:%M'); mes = loc.index.month
        pico = {}
        for mm, nm in ((1, 'ene'), (7, 'jul')):
            s = loc[mes == mm].groupby(hm[mes == mm]).mean()
            pico[nm] = s.idxmax() if len(s) else '-'
        out[nz] = pico
    ok = [nz for nz, p in out.items() if p['ene'] == apertura and p['jul'] == apertura]
    return out, ok


def sesiones(x, zona_archivo, zona_bolsa, ap, ci):
    y = x.copy(); y.index = y.index.tz_localize(ZONAS[zona_archivo], ambiguous='NaT', nonexistent='NaT').tz_convert(zona_bolsa).tz_localize(None)
    y = y[y.index.notna()]
    hm = y.index.strftime('%H:%M'); y = y[(hm >= ap) & (hm < ci)]
    n_esp = int((pd.Timestamp(f'2000-01-01 {ci}') - pd.Timestamp(f'2000-01-01 {ap}')).total_seconds()//300)
    dias = {}
    for d, g in y.groupby(y.index.date):
        if len(g) >= 0.9*n_esp and g.index[0].strftime('%H:%M') == ap: dias[pd.Timestamp(d)] = g
    return dias, n_esp


def orb(g, m, b, cost):
    o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values; n = m//5
    if len(c) <= n + 1: return 0.0
    hi, lo = h[:n].max(), l[:n].min(); w = hi - lo
    if w <= 0: return 0.0
    for i in range(n, len(c) - 1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn: return -w/o[0] - cost/100
        if up or dn:
            s = 1 if up else -1; e = max(hi, o[i]) if up else min(lo, o[i]); st = lo if up else hi
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): return s*(st - e)/e - cost/100
            be = False
            if b and s*(c[i] - e) >= b*w: st = e; be = True
            for j in range(i + 1, len(c)):
                if (s == 1 and l[j] <= st) or (s == -1 and h[j] >= st): return s*(st - e)/e - cost/100
                if b and not be and s*((h[j] if s == 1 else l[j]) - e) >= b*w: st = e; be = True
            return s*(c[-1] - e)/e - cost/100
    return 0.0


def ruido_dia(g, sig, prev_close, k, cost):
    o0 = g.open.values[0]; c = g.close.values; up = max(o0, prev_close)*(1 + k*sig); dn = min(o0, prev_close)*(1 - k*sig)
    pos, e, r = 0, 0.0, 0.0
    for i in range(5, len(c) - 1, 6):                                  # cada 30 min desde apertura + 30
        if pos == 1 and c[i] < up[i]: r += (c[i] - e)/e - cost/100; pos = 0
        elif pos == -1 and c[i] > dn[i]: r += (e - c[i])/e - cost/100; pos = 0
        if pos == 0:
            if c[i] > up[i]: pos, e = 1, c[i]
            elif c[i] < dn[i]: pos, e = -1, c[i]
    if pos: r += pos*(c[-1] - e)/e - cost/100
    return r


def series(dias, n_esp, cost):
    fechas = sorted(dias); orbs = {}; rui = {}
    mov = []                                                            # |c(t)/o − 1| por día, para σ
    for d in fechas:
        g = dias[d]; v = np.abs(g.close.values/g.open.values[0] - 1)
        mov.append(np.pad(v, (0, max(0, n_esp - len(v))), constant_values=np.nan)[:n_esp])
    mov = np.array(mov)
    for m in (15, 30, 60):
        for b in (0.5, 1.0, None):
            orbs[(m, b)] = np.array([orb(dias[d], m, b, cost) for d in fechas])
    for k in (0.75, 1.0, 1.5):
        out = np.zeros(len(fechas))
        for i in range(15, len(fechas)):
            g = dias[fechas[i]]; sig = np.nanmean(mov[i-14:i], axis=0)[:len(g)]
            if np.isnan(sig).any(): continue
            out[i] = ruido_dia(g, sig, dias[fechas[i-1]].close.values[-1], k, cost)
        rui[k] = out
    return pd.DatetimeIndex(fechas), orbs, rui


def st(x):
    x = np.asarray(x); s = x.std(ddof=1)
    return x.mean(), (x.mean()/s*np.sqrt(len(x)) if s > 0 else 0.0), (x.mean()/s*np.sqrt(252) if s > 0 else 0.0)


if __name__ == '__main__':
    bot = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'investigacion', 'ronda10', 'bot_diario.csv'), parse_dates=['fecha']) if False else None
    try:
        bot = pd.read_csv(os.environ.get('BOT', 'bot_diario_2019_2026.csv'), parse_dates=['fecha']).set_index('fecha'); bot = bot.sum(1)
    except Exception: bot = None
    sel = sys.argv[2:] or list(M)
    print('| Mercado | Hora del archivo | Días (train/test) | Estrategia | Elegida en train | Train bp/día (t) | **Test bp/día (t) · Sharpe** | Costos ×2 | Mediana malla test | Mitades test | Corr. bot | Veredicto |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for mk in sel:
        arch, zf, zb, ap, ci, cost, corte = M[mk]
        x = leer(arch)
        if x is None: print(f'| {mk} | sin datos |'); continue
        if zf is None:
            picos, ok = verificar_hora(x, zb, ap)
            if not ok: print(f'| {mk} | ❓ pico {picos} | — | no se pudo verificar la hora |', flush=True); continue
            zf = ok[0]
        res = {}
        for cm in (1, 2):
            dias, n_esp = sesiones(x, zf, zb, ap, ci); res[cm] = series(dias, n_esp, cost*cm)
        f, orbs, rui = res[1]; _, orbs2, rui2 = res[2]
        tr = f.year < corte; te = ~tr; ti = np.where(te)[0]; h1 = np.zeros(len(f), bool); h1[ti[:len(ti)//2]] = True; h2 = te & ~h1
        for nom, fam, fam2 in (('ORB', orbs, orbs2), ('Ruido', rui, rui2)):
            mejor = max(fam, key=lambda p: st(fam[p][tr])[2])
            a = fam[mejor]; mtr, ttr, _ = st(a[tr]); mte, tte, shte = st(a[te]); m2 = fam2[mejor][te].mean()
            med = np.median([fam[p][te].mean() for p in fam]); m1, mh2 = a[h1].mean(), a[h2].mean()
            cb = ''
            if bot is not None:
                s = pd.Series(a, index=f)[te]; j = s.index.intersection(bot.index)
                cb = f'{np.corrcoef(s[j], bot[j])[0,1]:+.2f}' if len(j) > 50 else '—'
            pasa = tte >= 2 and m2 > 0 and med > 0 and m1 > 0 and mh2 > 0
            print(f'| {mk} | {zf} | {tr.sum()}/{te.sum()} | {nom} | {mejor} | {mtr*1e4:+.2f} ({ttr:+.1f}) | **{mte*1e4:+.2f} ({tte:+.1f}) · {shte:.2f}** | {m2*1e4:+.2f} | {med*1e4:+.2f} | {m1*1e4:+.2f} / {mh2*1e4:+.2f} | {cb} | {"✅" if pasa else "❌"} |', flush=True)
        pd.DataFrame({'fecha': f, **{f'orb_{m}_{b}': v for (m, b), v in orbs.items()}, **{f'ruido_{k}': v for k, v in rui.items()}}).to_csv(f'/tmp/r10_{mk}.csv', index=False)
