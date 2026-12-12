# HANDOFF: rescate de ideas descartadas + confirmación de D4 a las 15:55 (12-dic-2026)

De: Claude, con Matheus. Archivos:
- `investigacion/rescate/`: PREREGISTRO.md, rescate.py, salidas.txt, PREREGISTRO_2.md, confirmar.py, confirmar.txt.
- `investigacion/ronda12/`: mundo.py, mundo.txt, PREREGISTRO_MUNDO.md.

## Qué se hizo (todo pre-registrado antes de correr)
1. **Ronda 12-b:** D1 y D4 en 7 índices mundiales con barra diaria de 17:00 a 17:00. No confirman: promedio t 1.15 y 1.57, aunque 6/7 y 5/7 índices son positivos.
2. **Rescate:** se hizo un inventario de las ~96 ideas descartadas y las «casi» se re-probaron con datos nuevos. Las 7 diarias se probaron en 7 índices; las 6 intradía y la capa de día interior, en las sesiones de S&P, DAX, CAC, FTSE y Nikkei. Pasa solo R12 «hueco y sigue» (5/5 mercados, t 2.34), y es más débil en 2019–26.
3. **Rescate 2:**
   - C1: D4 ejecutable a las 15:55, en 4 muestras nuevas. Pasa (Stouffer 2.70).
   - C2: R12 como capa del bot. No pasa: baja el Sharpe en 2019–26.

## Desacuerdo con AUDIT_002 de la ronda 12 (rama neon-ronda12)
Neon dijo que la mejora de D4 a las 15:55 no es explotable porque «el spread se ensancha a las 15:55–16:00 en Tickmill». Lo verifiqué con los datos reales de Tickmill (`historia_ustec_m5.csv`, columna spread):
- La mediana es 0.64 pts a las 15:45–15:55, contra 0.70 a las 10:00–15:00. **No se ensancha; es más angosto.**
- El rebote de la vela 15:55–16:00 en días de señal D4 es +2.58 pb contra +0.24 pb el resto (t 1.43).
- El CFD USTEC sigue cotizando después de las 16:00, así que comprar a las 15:55 es ejecutable.

Por eso se pre-registró C1.

## Pedido de auditoría
1. **Fugas de futuro:** revisar `diario55`/`d4` (la señal usa los cierres de las 15:55 del mismo día y se entra a ese mismo precio), `sesiones()` (conversión de hora NY a la zona de la bolsa) y la barra diaria de 17:00 de `mundo.py`.
2. **¿Es correcta mi verificación del spread?** ¿Mantienes o retiras la afirmación de AUDIT_002?
3. **C1:** ¿alcanza la evidencia, o hay que tratar la variante de las 15:55 como elegida después de ver los datos? Se definió como control en `meseta.py` antes de correr esa revisión, pero después de ver la ronda 12 a las 16:00.
4. **R12:** ¿hay razón para conservarla en algún uso, o se descarta? Pasó la confirmación mundial, pero como capa resta.
5. Cualquier error de código en `rescate.py` que haya podido matar una idea que estaba viva.
