"""Medición de la apertura de NY ante el horario 23/5 (desde el 6/7-dic-2026). No opera ni cambia el bot.

Con las velas de 5 min de Tickmill (historia_ustec_m5.csv), por día:
- rango_pct: rango 9:30–10:00 como % del precio de apertura
- rango_atr: rango 9:30–10:00 / promedio de los rangos diarios de los 14 días previos (quita el efecto del VIX)
- vol30: % del volumen de ticks del día que ocurre 9:30–10:00. SOLO INFORMATIVO (AUDIT_017 A5): el tick_volume del CFD de Tickmill
  cuenta cotizaciones del bróker (casi plano, ~6/78 = 7.7%), no volumen real del Nasdaq, así que no dispara la alerta
- gap_atr: |apertura 9:30 − cierre 16:00 anterior| / ATR de 14 días
Compara las últimas 20 sesiones y todo lo posterior al 23/5 contra la base previa (jun-2025 → 4-dic-2026).
Salida: medicion_apertura.csv (por día) y medicion_apertura.md (resumen)."""
import os
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
INICIO_23_5 = pd.Timestamp('2026-12-07')        # primer día de bolsa con sesión nocturna (domingo 6-dic en la noche)


def medir(m5):
    m5 = m5.copy()
    m5['ny'] = pd.to_datetime(m5['ny'])
    m5['d'] = m5['ny'].dt.normalize()
    filas = []
    for d, g in m5.groupby('d'):
        g = g.sort_values('ny')
        t = g['ny'].dt.hour * 60 + g['ny'].dt.minute
        ap = g[(t >= 570) & (t < 600)]
        if len(ap) < 6 or len(g) < 70 or t.min() > 570 or t.max() < 950 or g['tick_volume'].sum() <= 0:
            continue                                              # solo días completos (≥ 70 de 78 velas) con las 6 velas de apertura
        filas.append(dict(fecha=d, apertura=ap['open'].iloc[0], cierre=g['close'].iloc[-1],
                          rango=ap['high'].max() - ap['low'].min(), rango_dia=g['high'].max() - g['low'].min(),
                          vol30=ap['tick_volume'].sum() / g['tick_volume'].sum()))
    df = pd.DataFrame(filas).set_index('fecha')
    atr = df['rango_dia'].rolling(14).mean().shift(1)             # solo días anteriores
    df['rango_pct'] = df['rango'] / df['apertura'] * 100
    df['rango_atr'] = df['rango'] / atr
    df['vol30'] = df['vol30'] * 100
    df['gap_atr'] = (df['apertura'] - df['cierre'].shift(1)).abs() / atr
    return df[['rango_pct', 'rango_atr', 'vol30', 'gap_atr']].dropna()


def resumen(df):
    base = df[df.index < INICIO_23_5]
    despues = df[df.index >= INICIO_23_5]
    ult = df.tail(20)
    nombres = {'rango_pct': 'Rango de apertura (% del precio)', 'rango_atr': 'Rango de apertura / ATR 14 días',
               'vol30': 'Ticks 9:30–10:00 (% de la sesión; informativo, no alerta)', 'gap_atr': 'Gap de apertura / ATR 14 días'}
    lin = [f"# Medición de la apertura (23/5)\n",
           f"Actualizado: {df.index.max().date()} · base: {len(base)} días ({base.index.min().date()} → {base.index.max().date()}) · "
           f"después del 23/5: {len(despues)} días\n",
           "| Medida | Base (media) | Últimas 20 sesiones | Percentil de las últimas 20 en la base | Desde el 23/5 |",
           "|---|---|---|---|---|"]
    alertas = []
    for c, nom in nombres.items():
        mb, mu = base[c].mean(), ult[c].mean()
        # percentil de la media de 20 días contra las medias móviles de 20 días de la base
        mov = base[c].rolling(20).mean().dropna()
        pct = (mov < mu).mean() * 100 if len(mov) else np.nan
        md = f"{despues[c].mean():.2f}" if len(despues) else '—'
        lin.append(f"| {nom} | {mb:.2f} | {mu:.2f} | {pct:.0f}% | {md} |")
        if c == 'rango_atr' and len(despues) >= 20 and pct < 5:    # vol30 no alerta: tick_volume del CFD no es volumen real (A5)
            alertas.append(nom)
    lin.append('')
    lin.append('**Alerta:** ' + (', '.join(alertas) + ' por debajo del 5% más bajo de la base. Revisar el ORB con datos.'
                                 if alertas else 'ninguna (se activa con el rango/ATR, ≥ 20 sesiones después del 23/5 y percentil < 5%).'))
    return '\n'.join(lin) + '\n'


if __name__ == '__main__':
    df = medir(pd.read_csv(os.path.join(AQUI, 'historia_ustec_m5.csv')))
    df.round(4).to_csv(os.path.join(AQUI, 'medicion_apertura.csv'))
    txt = resumen(df)
    open(os.path.join(AQUI, 'medicion_apertura.md'), 'w', encoding='utf-8').write(txt)
    print(txt)
    if '**Alerta:** ninguna' not in txt:                          # que la alerta se vea en GitHub, no solo en el .md (A5)
        print('::warning::Medición de la apertura (23/5): ' + txt.split('**Alerta:** ')[1].strip())
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write(txt)
