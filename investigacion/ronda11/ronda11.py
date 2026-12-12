"""Ronda 11 (ver PREREGISTRO.md, commit beab116): H1 tamaño por volatilidad, H2 área de valor TPO, H3 signo ayer×noche."""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda4')); sys.path.insert(0, os.path.join(AQ, '..', 'ronda9'))
from comun import R, USD, COSTO, dias, ts
from ronda9 import gestionar
here = os.getcwd(); sys.path.insert(0, os.path.join(R, 'investigacion', 'scripts'))
from noticias_10am import cargar, serie
os.chdir(here)
FIN = 76                                                     # cierre de la vela 15:50–15:55 (el bot cierra a las 15:55)

def sharpe(x): x = np.asarray(x, float); return x.mean()/x.std(ddof=1)*np.sqrt(252) if x.std() > 0 else 0.0

def boot_dsh(a, b, B=2000, blq=20, seed=1):
    rng = np.random.default_rng(seed); n = len(a); k = int(np.ceil(n/blq)); out = []
    for _ in range(B):
        idx = np.concatenate([np.arange(s, s+blq) % n for s in rng.integers(0, n, k)])[:n]
        out.append(sharpe(a[idx]) - sharpe(b[idx]))
    return np.percentile(out, [5, 95])

def peor20(x): c = pd.Series(x).rolling(20).sum(); return c.min()

# ---------------- H1 ----------------
def h1(D, bot, ven):
    f = sorted(D); c = pd.Series({d: D[d]['c'][-1] for d in f}); r = c.pct_change()
    sig = r.rolling(ven).std().shift(1); ref = sig.rolling(250, min_periods=120).median()
    m = (ref/sig).clip(0.5, 1.5)
    df = pd.DataFrame({'b': bot, 'm': m}).dropna()
    return df.b.values, (df.b*df.m).values, df.m.mean(), df.index

# ---------------- H2 ----------------
def perfil(g, pct=0.70):
    w = 0.0005*g['c'][-1]; lo = np.floor(g['l']/w).astype(int); hi = np.floor(g['h']/w).astype(int)
    base = lo.min(); cnt = np.zeros(hi.max()-base+1)
    for a, b in zip(lo-base, hi-base): cnt[a:b+1] += 1
    p = int(np.argmax(cnt)); i = j = p; tot = cnt.sum(); s = cnt[p]
    while s < pct*tot:
        up = cnt[j+1] if j+1 < len(cnt) else -1; dn = cnt[i-1] if i-1 >= 0 else -1
        if up >= dn: j += 1; s += cnt[j]
        else: i -= 1; s += cnt[i]
    return (base+i)*w, (base+j+1)*w, (base+p+0.5)*w          # VAL, VAH, POC

def h2(D, fomc, pct=0.70, modo='a', k=1.0):
    f = sorted(D); out = {}
    for d0, d in zip(f[:-1], f[1:]):
        g = D[d]; pnl = 0.0
        if d not in fomc:
            val, vah, poc = perfil(D[d0], pct); buf = 0.0005*g['c'][-1]
            if modo == 'a':
                for t in range(6, 66):
                    hm, lm, c = g['h'][:t+1].max(), g['l'][:t+1].min(), g['c'][t]
                    if hm > vah and c < vah and c > poc:
                        e = c; x = gestionar(g, t, -1, e, hm+buf, poc, FIN); pnl = -(x-e)*USD - k*COSTO; break
                    if lm < val and c > val and c < poc:
                        e = c; x = gestionar(g, t, 1, e, lm-buf, poc, FIN); pnl = (x-e)*USD - k*COSTO; break
            else:
                o = g['o'][0]
                if o > vah or o < val:
                    for t in range(5, 66):
                        dentro = np.all((g['c'][t-5:t+1] < vah) & (g['c'][t-5:t+1] > val))
                        if not dentro: continue
                        e = g['c'][t]
                        if o > vah: x = gestionar(g, t, -1, e, g['h'][:t+1].max()+buf, val, FIN); pnl = -(x-e)*USD - k*COSTO
                        else:       x = gestionar(g, t, 1, e, g['l'][:t+1].min()-buf, vah, FIN); pnl = (x-e)*USD - k*COSTO
                        break
        out[d] = pnl
    return pd.Series(out)

# ---------------- H3 ----------------
def celdas(D):
    f = sorted(D); out = {}
    for d0, d in zip(f[:-1], f[1:]):
        a = np.sign(D[d0]['c'][-1]-D[d0]['o'][0]); b = np.sign(D[d]['o'][0]-D[d0]['c'][-1]); out[d] = f'{"+" if a>=0 else "-"}{"+" if b>=0 else "-"}'
    return pd.Series(out)

if __name__ == '__main__':
    src = open(os.path.join(R, 'investigacion', 'scripts', 'calendario.py')).read().split('T=pd.read_pickle')[0]; Gc = {}; exec(src, Gc)
    F = Gc['FOMC']; fomc = set(pd.to_datetime(F.split() if isinstance(F, str) else F))
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0)
    GA = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(GA)
    GB = cargar(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0); oB, rB = serie(GB, False); os.chdir(here)
    botA, botB = oA+rA, oB+rB

    print('## H1 tamaño por volatilidad\n| Ventana | Periodo | Sharpe bot | Sharpe con m | Mejora | 1.ª / 2.ª mitad (mejora) | IC90 mejora | Exposición media | Peor 20 días bot / con m |\n|---|---|---|---|---|---|---|---|---|')
    for ven in (20, 10, 40):
        for per, D, bot in (('2019–26', A, botA), ('2011–18', B, botB)):
            b, n, em, idx = h1(D, bot, ven); h = len(b)//2
            ic = boot_dsh(n, b) if per == '2019–26' else (np.nan, np.nan)
            print(f'| {ven} | {per} | {sharpe(b):.2f} | {sharpe(n):.2f} | {sharpe(n)-sharpe(b):+.2f} | {sharpe(n[:h])-sharpe(b[:h]):+.2f} / {sharpe(n[h:])-sharpe(b[h:]):+.2f} | [{ic[0]:+.2f}, {ic[1]:+.2f}] | {em:.2f} | {peor20(b):,.0f} / {peor20(n):,.0f} |')

    print('\n## H2 área de valor TPO\n| Variante | Días con operación | $/trade | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) |\n|---|---|---|---|---|---|---|---|')
    for modo, nom in (('a', 'H2a rechazo → POC'), ('b', 'H2b regla del 80%')):
        for pct in (0.70, 0.60, 0.80):
            s = h2(A, fomc, pct, modo); s2 = h2(A, fomc, pct, modo, 2.0); sb = h2(B, set(), pct, modo); h = len(s)//2
            act = s[s != 0]; c = pd.concat([s, botA], axis=1).dropna().corr().iloc[0, 1]
            print(f'| {nom} {pct:.0%}{" (central)" if pct == 0.70 else ""} | {len(act)} | {act.mean():+.1f} | {s.mean():+.2f} ({ts(s):+.2f}) | {s.iloc[:h].mean():+.2f} / {s.iloc[h:].mean():+.2f} | {s2.mean():+.2f} | {c:+.2f} | {sb.mean():+.2f} ({ts(sb):+.2f}) |')

    print('\n## H3 signo de ayer × signo de la noche (celda elegida en la 1.ª mitad de 2019–26)\n| Componente | Celda (ayer, noche) | $/día celda 1.ª mitad | Mejora 2.ª mitad 2019–26 (t) | Mejora 2011–18 (t) | t combinada |\n|---|---|---|---|---|---|')
    cA, cB = celdas(A), celdas(B)
    for nom, xA, xB in (('ORB', oA, oB), ('Ruido', rA, rB)):
        df = pd.concat([xA.rename('x'), cA.rename('c')], axis=1).dropna(); h = len(df)//2; p1 = df.iloc[:h]; p2 = df.iloc[h:]
        peor = p1.groupby('c').x.mean().idxmin(); m1 = p1[p1.c == peor].x.mean()
        g2 = -p2.x.where(p2.c == peor, 0.0)                                      # mejora diaria = no perder lo de esa celda
        dB = pd.concat([xB.rename('x'), cB.rename('c')], axis=1).dropna(); gB = -dB.x.where(dB.c == peor, 0.0)
        comb = pd.concat([g2, gB])
        print(f'| {nom} | {peor} | {m1:+.2f} | {g2.mean():+.2f} ({ts(g2):+.2f}) | {gB.mean():+.2f} ({ts(gB):+.2f}) | {ts(comb):+.2f} |')
