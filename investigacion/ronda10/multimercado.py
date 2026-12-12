"""Ronda 10 — ORB + zona de ruido en otros mercados, con parámetros por mercado (ver PREREGISTRO.md).
Uso: python3 multimercado.py <carpeta de datos> [mercado ...]   (sin mercados: todos los que encuentre)
Cada archivo se pasa a la hora local de la bolsa según su zona (verificada con verificar_hora())."""
import sys, os, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
D = sys.argv[1] if len(sys.argv) > 1 else '.'

# mercado: (archivo, zona del archivo, zona de la bolsa, apertura, cierre, costo %, división train/test)
M = {
    'nasdaq_control': ('nsx', 'NY', 'America/New_York', '09:30', '16:00', 0.01, 2019),
    'sp500':   ('spxusd', None, 'America/New_York', '09:30', '16:00', 0.01, 2019),
    'dax':     ('grxeur', None, 'Europe/Berlin', '09:00', '17:30', 0.008, 2019),
    'cac':     ('frxeur', None, 'Europe/Paris', '09:00', '17:30', 0.015, 2019),
    'stoxx50': ('etxeur', None, 'Europe/Berlin', '09:00', '17:30', 0.015, 2019),
    'ftse':    ('ukxgbp', None, 'Europe/London', '08:00', '16:30', 0.0125, 2019),
    'nikkei':  ('jpxjpy', None, 'Asia/Tokyo', '09:00', '15:00', 0.025, 2019),
    'hangseng': ('hkxhkd', None, 'Asia/Hong_Kong', '09:30', '12:00', 0.03, 2019),
    'asx200':  ('auxaud', None, 'Australia/Sydney', '10:00', '16:00', 0.02, 2019),
    'wti':     ('wtiusd', None, 'America/New_York', '09:00', '14:30', 0.03, 2019),
    'brent':   ('bcousd', None, 'America/New_York', '09:00', '14:30', 0.03, 2019),
    'plata':   ('xagusd', None, 'America/New_York', '08:25', '13:25', 0.03, 2019),
    'dolar':   ('udxusd', None, 'America/New_York', '08:20', '15:00', 0.02, 2019),
    'oro':     ('xauusd', None, 'America/New_York', '08:20', '13:30', 0.01, 2019),
    'dow':     ('m5_usa30idxusd', 'NY', 'America/New_York', '09:30', '16:00', 0.01, 2023),
    'bitcoin': ('btcusdt', 'UTC', 'America/New_York', '09:30', '16:00', 0.06, 2023),
}
ZONAS = {'EST': 'Etc/GMT+5', 'NY': 'America/New_York', 'UTC': 'UTC'}


def leer(nombre):
    pat = [f for f in glob.glob(os.path.join(D, '**', f'*{nombre}*'), recursive=True) if f.endswith(('.csv', '.csv.gz'))]
    if not pat: return None
    fr = []
    for f in sorted(pat):
        x = pd.read_csv(f); c = next((k for k in ('t', 'est', 'ny', 'utc') if k in x.columns), x.columns[0])
        x['t'] = pd.to_datetime(x[c], format='mixed'); fr.append(x[['t', 'open', 'high', 'low', 'close']])
    x = pd.concat(fr).drop_duplicates('t').sort_values('t').set_index('t')
    return x


def verificar_hora(x, zona_bolsa, apertura):
    """Para cada zona candidata: ¿en qué hora local de la bolsa cae el pico de volatilidad, en enero y en julio?"""
    r = (x.close/x.open - 1).abs(); out = {}
    for nz, z in ZONAS.items():
        loc = r.copy(); loc.index = loc.index.tz_localize(z, ambiguous='NaT', nonexistent='NaT').tz_convert(zona_bolsa); loc = loc[loc.index.notna()]
        a0 = pd.Timestamp(f'2000-01-01 {apertura}'); hh = loc.index.hour*60 + loc.index.minute; m0 = a0.hour*60 + a0.minute
        loc = loc[(hh >= m0 - 60) & (hh <= m0 + 60)]                      # pico buscado solo cerca de la apertura (±1 h)
        hm = loc.index.strftime('%H:%M'); mes = loc.index.month
        pico = {}
        for mm, nm in ((1, 'ene'), (7, 'jul')):
            s = loc[mes == mm].groupby(hm[mes == mm]).mean()
            pico[nm] = s.idxmax() if len(s) else '-'
        out[nz] = pico
    def anclas(mes):
        a0 = pd.Timestamp(f'2000-01-01 {apertura}'); a = {(a0 + pd.Timedelta(minutes=d)).strftime('%H:%M') for d in (-10, -5, 0, 5)}
        for hny in ('08:30', '09:30', '10:00'):
            a.add(pd.Timestamp(f'2020-{mes:02d}-15 {hny}').tz_localize('America/New_York').tz_convert(zona_bolsa).strftime('%H:%M'))
        return a
    ok = [nz for nz, p in out.items() if p['ene'] in anclas(1) and p['jul'] in anclas(7)]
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
    """Port en % de orb_x del bot: lado más cercano a la apertura si una vela rompe los dos; sacudida 0.6% en una vela; BE a b% del precio."""
    o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values; n = m//5; F = len(c) - 1
    if F <= n: return 0.0
    hi, lo = h[:n].max(), l[:n].min()
    for i in range(n, F + 1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1; e = max(hi, o[i]) if s == 1 else min(lo, o[i])
            return s*((lo if s == 1 else hi) - e)/e - cost/100
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): return s*(st - e)/e - cost/100
            if i > 0 and s*(c[i]/c[i-1]-1) < -0.006: return s*(c[i] - e)/e - cost/100
            maxp = max(0.0, s*(c[i]-e)/e)
            for j in range(i+1, F + 1):
                piso = st
                if b and maxp >= b/100: piso = max(st, e) if s == 1 else min(st, e)
                if (s == 1 and l[j] <= piso) or (s == -1 and h[j] >= piso):
                    x = min(piso, o[j]) if s == 1 else max(piso, o[j]); return s*(x - e)/e - cost/100
                maxp = max(maxp, s*((h[j] if s == 1 else l[j]) - e)/e)
                if s*(c[j]/c[j-1]-1) < -0.006: return s*(c[j] - e)/e - cost/100
            return s*(c[F] - e)/e - cost/100
    return 0.0


def ruido_dia(g, sig, prev_close, k, cost, activa=0.0067, paso=0.0033, stop=0.01):
    """Port en % de ruido_x del bot: revisión cada 30 min desde apertura+30, salida si vuelve tras max(banda, VWAP),
    escalera (se activa a +0.67%, escalones de 0.33%) y stop de 1%, revisados en cada vela."""
    o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values; F = len(c) - 1; op = o[0]
    ub = max(op, prev_close)*(1 + k*sig); lb = min(op, prev_close)*(1 - k*sig)
    tp = (h + l + c)/3; vw = np.cumsum(tp)/np.arange(1, len(c)+1)
    pos, e, ie, maxp, r = 0, 0.0, 0, 0.0, 0.0
    for i in range(F):
        if pos and i > ie:
            niv = [e*(1 - pos*stop)]
            if maxp >= activa: niv.append(e*(1 + pos*((maxp//paso)*paso - paso)))
            malo = max(niv) if pos == 1 else min(niv)
            if (pos == 1 and l[i] <= malo) or (pos == -1 and h[i] >= malo):
                x = min(malo, o[i]) if pos == 1 else max(malo, o[i]); r += pos*(x - e)/e - cost/100; pos = 0
            else: maxp = max(maxp, pos*((h[i] if pos == 1 else l[i]) - e)/e)
        if (i + 1) % 6: continue
        old = pos
        if pos == 1 and c[i] < max(ub[i], vw[i]): r += (c[i] - e)/e - cost/100; pos = 0
        elif pos == -1 and c[i] > min(lb[i], vw[i]): r += (e - c[i])/e - cost/100; pos = 0
        if pos == 0:
            s = 1 if c[i] > ub[i] else -1 if c[i] < lb[i] else 0
            if s and old == s: r -= (c[i] - e)/e*s - cost/100; pos = s          # seguía en la misma dirección: no se cerró
            elif s: pos, e, ie, maxp = s, c[i], i, 0.0
    if pos: r += pos*(c[F] - e)/e - cost/100
    return r


def series(dias, n_esp, cost):
    fechas = sorted(dias); orbs = {}; rui = {}
    mov = []                                                            # |c(t)/o − 1| por día, para σ
    for d in fechas:
        g = dias[d]; v = np.abs(g.close.values/g.open.values[0] - 1)
        mov.append(np.pad(v, (0, max(0, n_esp - len(v))), constant_values=np.nan)[:n_esp])
    mov = np.array(mov)
    for m in (15, 30, 60):
        for b in (0.25, 0.5, 1.0):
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
            if len(ok) > 1: zf = 'NY' if 'NY' in ok else ok[0]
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
