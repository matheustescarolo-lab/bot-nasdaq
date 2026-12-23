"""Estudio de D4 con filtro de profundidad: 3 cierres bajistas y una caída acumulada de al menos U%.
Datos: velas de 5 min en hora de Nueva York, 2011–2026. Un contrato MNQ = US$2 por punto."""
import numpy as np
import pandas as pd

COSTO_PTS = 1.5                    # spread + deslizamiento por lado, en puntos del índice
USD_PUNTO = 2.0
UMBRALES = np.arange(0.0, 4.01, 0.1)


def diario(ruta):
    x = pd.read_csv(ruta, parse_dates=['ny'])
    x = x[(x.ny.dt.time >= pd.Timestamp('09:30').time()) & (x.ny.dt.time <= pd.Timestamp('15:55').time())]
    g = x.groupby(x.ny.dt.normalize())
    d = pd.DataFrame({'cierre': g.close.last(), 'n': g.close.size()})
    e = x[x.ny.dt.time == pd.Timestamp('15:55').time()].set_index(x.ny[x.ny.dt.time == pd.Timestamp('15:55').time()].dt.normalize())
    d['entrada'] = e.open                        # se compra a las 15:55, apertura de la última vela
    return d[d.n >= 70].dropna()                 # los medios días no se operan


def senales(d, umbral):
    """Señal del día: 3 cierres bajistas seguidos y caída acumulada de al menos 'umbral' %."""
    b = d.cierre < d.cierre.shift(1)
    caida = (d.cierre / d.cierre.shift(3) - 1) * 100
    return b & b.shift(1, fill_value=False) & b.shift(2, fill_value=False) & (caida <= -umbral)


def operar(d, umbral):
    s, p, c = senales(d, umbral).values, d.entrada.values, d.cierre.values
    out, i = [], 0
    while i < len(d) - 1:
        if not s[i]:
            i += 1; continue
        j = i + 1
        while j < len(d) - 1 and j - i < 5 and c[j] <= c[j - 1]:
            j += 1
        pts = p[j] - p[i]
        out.append((d.index[i], d.index[j], pts * USD_PUNTO - COSTO_PTS * USD_PUNTO))
        i = j + 1
    return pd.DataFrame(out, columns=['entra', 'sale', 'usd'])


def estadistica(t):
    """Promedio por operación, estadístico t y % de aciertos."""
    x = t.usd
    return dict(n=len(x), media=x.mean(), t=x.mean() / x.std(ddof=1) * np.sqrt(252), aciertos=(x > 0).mean())


def elegir(d):
    """Umbral con mejor promedio por operación (mínimo 30 operaciones)."""
    r = {u: operar(d, u) for u in UMBRALES}
    r = {u: t for u, t in r.items() if len(t) >= 30}
    return max(r, key=lambda u: r[u].usd.mean())


def main():
    d = diario('historia_nas_dukascopy.csv')
    u = elegir(d['2019':'2026'])
    print('umbral elegido', round(u, 1))
    for nombre, a, b in (('diseño', '2019', '2022'), ('fuera de muestra', '2023', '2026')):
        print(nombre, estadistica(operar(d[a:b], u)))
    for m in ('nsx', 'spx', 'grx'):
        print(m, estadistica(operar(diario(f'datos/{m}_m5.csv'), u)))


if __name__ == '__main__':
    main()
