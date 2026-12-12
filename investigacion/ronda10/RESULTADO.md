# Ronda 10 — Resultado (12-dic-2026)

Método: `PREREGISTRO.md` (con enmiendas registradas antes de ver cada mercado). Port del bot en % del precio, validado contra el bot real (correlación diaria 0.89). Parámetros elegidos en 2011–18 y probados en 2019–26 (Dow y bitcoin: 2019–22 → 2023–26). bp = centésimas de 1% del nocional por día.

| Mercado | Mejor ORB, prueba bp/día (t) | Mejor ruido, prueba bp/día (t) | Veredicto |
|---|---|---|---|
| Nasdaq (control) | +0.98 (+0.8)* | +2.50 (+2.3) | control OK (*el ORB de 2011–18 elige 60 min, que falla después) |
| **DAX** | **+3.37 (+2.7), Sharpe 0.99, corr. con el bot −0.02** | +0.24 (+0.2) | **✅ ORB 15 min** |
| S&P 500 | +0.02 (0.0) | +1.33 (+1.2) | ❌ |
| Dow | −0.94 | −1.07 | ❌ |
| CAC 40 | +0.46 | −2.20 | ❌ |
| FTSE 100 | +0.74 | −0.43 | ❌ |
| Euro Stoxx 50 | — | — | hora no verificable |
| Nikkei | +0.72 (train t 3.9) | −0.34 | ❌ |
| Hang Seng (mañana) | −1.67 | −0.32 | ❌ |
| ASX 200 | +0.03 (train t 2.9) | −0.43 | ❌ |
| WTI | +3.91 (+1.3), costos ×2 +0.97, mitades + | +1.09 | ❌ (🟡 le falta t) |
| Brent | +0.70 (train t 3.3) | −0.84 | ❌ |
| Plata / oro / índice dólar | −4.20 / −0.50 / −1.02 | −0.64 / −0.51 / −1.32 | ❌ |
| Bitcoin | +0.54 | +1.26 | ❌ |
| 34 acciones del Nasdaq-100 (cartera) | −1.19 | −2.57 (t −3.5) | ❌ |

## DAX ORB (rango de 15 min desde las 9:00 de Fráncfort, BE a +0.25%, sacudida 0.6%, cierre 17:30)
Chequeos extra (definidos antes de correrlos):
1. Malla: los **36 de 36** pares (m 10–60 × BE 0.15–sin BE) son positivos en las DOS eras; m 10–15 es la meseta más fuerte.
2. Por año: 14 de 16 años positivos (2013 −1.2, 2019 −0.1).
3. Sin sacudida: 2011–18 +2.75 (t 2.2), 2019–26 +3.02 (t 2.5). Sin BE: +3.22 / +1.82.
4. 2011–18 +2.83 (t 2.3) · 2019–26 +3.37 (t 2.7) · 16 años t 3.6.
5. Costos ×2: +2.03 / +2.57.
Al revés que el ORB del Nasdaq, **sí funciona en 2011–18**, y no se correlaciona con el bot.

### Dentro de las mismas cuentas FTMO (`ftmo_dax.py`, secuencial, 1 cuenta, 3 años, + escalado)
| Era · escenario | Sin DAX | + DAX $200k nocional | + DAX $300k |
|---|---|---|---|
| 2019–26 realista | $83.5k | $114.3k (+$30.7k [IC90 +11.4k, +54.8k]) | $124.8k (+$41.3k) |
| 2019–26 mitad de ventaja | $74.7k | $78.6k (+$3.9k) | $119.5k (+$44.8k) |
| 2019–26 costos ×2 | $51.0k | $76.3k (+$25.3k) | $82.5k (+$31.5k) |
| **2011–18 realista** | **−$5.4k (pierde 96%)** | **+$12.7k (pierde 0%)** | **+$25.7k (pierde 2%)** |
| 2011–18 mitad | −$7.5k | +$7.9k | +$21.1k |
Contras: con DAX la fondeada se quema más (3.0 → 5.2 veces en 3 años en 2019–26) y los arranques de 2023+ salen apenas negativos (−$3k a −$4k): el DAX estuvo flojo en 2023–24.

### Plan año 1 (portafolio9 bootstrap, plan E: +3 FTMO desde enero, reserva $10k)
| | ≥$50k en 2027 | Pierde en 2027 | Mediana 2027+28 |
|---|---|---|---|
| Plan E sin DAX | 41% | 30% | $118k |
| **Plan E + DAX $200k** | **54%** | **24%** | **$200k** |
| Plan E + DAX $300k | 56% (49% con mitad de ventaja) | 28% | $216k |

## Otras fuentes revisadas
- FTMO Futures (producto aparte desde ago-2026: hasta 3 cuentas fondeadas, 90%, bots y copia entre cuentas propias permitidos): con el bot ❌. El drawdown que sube con el balance y el límite diario duro restan (plan E: 41% → 37–40%).
- Arbitraje de funding en cripto: ~8% al año a fines de 2026 y 67 días negativo en 2026; con poco capital no mueve la aguja.
- Afiliados de FTMO (8–20% de la primera compra de cada referido): opción para el canal de YouTube, no para el bot.

## Estado
CANDIDATO, sin cambio al bot. Falta:
1. Segunda fuente de datos del DAX (historial GER40 de FTMO/Tickmill en MT5) → checklist de enero.
2. Spread real de GER40.cash en FTMO de 9:00 a 9:20.
3. Módulo del DAX en el bot + pruebas en demo.
4. Auditoría de Neon + «sí» de Matheus.
Es 1 pase entre ~30 pruebas (por azar se espera ~0.7); lo que lo separa del azar es la malla 36/36 positiva y que funciona en las dos eras.

## Segunda fuente: Tickmill DE40 (12-dic, `dax_tickmill.py`, datos en `extra/de40_m5_tickmill.csv`)
- 367 días (jul-2025 → dic-2026); 347 en común con HistData. Correlación diaria del ORB **0.83**, mismo signo el 96% de los días. Media en las fechas comunes: Tickmill +2.55 bp/día contra HistData +2.91 → **la segunda fuente confirma el resultado**.
- Pico de volatilidad a las 9:00 de Fráncfort (la hora está bien).
- Spread real de Tickmill: 0.6 puntos de 9:00 a 9:30 y 0.5 después (~0.0021% del precio por lado). El backtest supone 0.008% ida y vuelta, así que es conservador. Falta medir el de FTMO.
- Ojo, lo más reciente está flojo: 2025 +4.83 bp/día, 2026 +0.43, y los últimos 20 días (después de HistData) −8.98. Es una muestra chica, pero se vigila.
