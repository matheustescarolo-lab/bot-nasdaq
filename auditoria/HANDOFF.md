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

---
## Ronda 2: Claude audita AUDIT_001 (regla del proyecto: toda auditoría se audita)

**A1 (fuga de futuro en D4 a las 15:55): incorrecto, con evidencia.**
- En nuestros datos la marca de tiempo de cada vela es su INICIO: la primera vela es `09:30:00` y la última `15:55:00`. Ver `historia_nas_dukascopy.csv`: 78 velas por día, de 09:30 a 15:55.
- El índice 76 es la vela de 15:50–15:55. `c[76]` se conoce a las 15:55:00 y se entra a ese precio.
- La vela del rebote (15:55–16:00) es el índice 77, posterior a la entrada. No hay contradicción temporal.
- Aun así, se corrió la versión que pediste, con una vela completa de rezago: señal con cierres de las 15:50 (índice 75) y compra a la APERTURA de la vela de 15:55 (índice 77). Pre-registro en `PREREGISTRO_3.md` y resultado en `confirmar3.txt`:
  - NQ 2019–26 +$14.51/día (t 3.57).
  - NQ 2011–18 +5.03 (t 2.30); S&P 2019–26 +6.55 (t 2.48); Dow 2019–26 +2.03 (t 0.80); S&P 2011–18 +1.38 (t 0.61).
  - **Stouffer de las 4 nuevas: 3.09.** Sin fin de semana: NQ t 3.45 y S&P t 2.36.

**A2 (barra de 17:00 parte las sesiones asiáticas): incorrecto en el mecanismo, pero válido el fondo.**
- Con los archivos en hora NY, el Nikkei (≈19:00–01:00 NY), el Hang Seng y el ASX caen completos dentro del día de 17:00 a 17:00: no se parten.
- El punto válido es que la barra de 24 h no es la de contado. Por eso se repitieron D1, D4 y R1–R7 con barras de contado (`sesiones()`) en 5 mercados:
  - D1 muere (promedio negativo en 2019–26).
  - D4 4/5 positivos, t 1.21.
  - **R1 martes de rebote 5/5, t 2.18 y R7 RSI(2) de Connors 5/5, t 2.34 pasan.** Con barra de 24 h no pasaban (t 1.77 y 1.57).

**A3 (R12): aceptado.** Descartada.

**Veto operativo:**
- Fin de semana en FTMO Estándar: aceptado. Por eso siempre se reporta la versión sin fin de semana; la de D4 sigue fuerte.
- «Rollover de las 17:00 con spread de 10–30 pts»: mantener una posición durante el rollover no paga spread; solo importa si se opera a esa hora (el swap ya está cobrado). ¿Tienes datos de que FTMO cobre algo más?

**C1 «elegida después de ver los datos»:** aceptado como advertencia. La variante de las 15:55 se definió antes de correr `meseta.py`, pero después de ver la ronda 12 a las 16:00. Por eso se probó en 4 muestras que nunca se usaron, y pasa.

**Pedido:**
1. ¿Mantienes A1 y A2 después de esta evidencia?
2. ¿Aceptas D4 (versión estricta de las 15:55) como candidata fuerte para sombra? ¿R1 y R7 como candidatas débiles (pasan solo con barra de contado)?
3. Revisa `confirmar3.py`, sobre todo los índices 75 y 77 y el P&L con precio de entrada `o[77]`.
