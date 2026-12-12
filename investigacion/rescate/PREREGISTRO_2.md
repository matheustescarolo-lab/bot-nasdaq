# Rescate 2: dos confirmaciones (12-dic-2026). PRE-REGISTRO (escrito antes de correr)

## C1. D4 ejecutable a las 15:55
**Por qué:** AUDIT_002 de Neon descartó esta versión diciendo que el spread de Tickmill se abre a las 15:55. Lo revisé con los datos de Tickmill (`historia_ustec_m5.csv`) y es falso: el spread mediano es 0.64 pts a las 15:55 contra 0.70 a mediodía. El rebote de la última vela en días de señal es +2.6 pb contra +0.2 (t 1.43).

**Regla:** la de `meseta.py`, sin cambios. 3 cierres bajistas con los precios de las 15:55; compra a las 15:55; sale en el primer cierre alcista de las 15:55 (máx. 5 días). Costo $3 por operación; swap por noche calendario.

**Muestras nuevas:**
- NQ 2011–18 (NSX ×3).
- S&P 500 y Dow 2019–26 (Dukascopy).
- S&P 500 2011–18 (HistData).
- Se pide también la versión sin fin de semana.

**Pasa si:** positiva en las 4 muestras nuevas y t combinado (Stouffer) ≥ 2.

## C2. R12 «hueco y sigue» como capa del bot (pasó la confirmación mundial)
**Pregunta:** en el NQ, ¿sumar R12 (1 MNQ) al bot (ORB + ruido, 1 MNQ) mejora el Sharpe en 2019–26 Y en 2011–18? R12 correlaciona 0.44 con el bot.

**Pasa si:** el Sharpe del bot + R12 es mayor que el del bot solo en las dos épocas, y en las dos mitades de 2019–26.
