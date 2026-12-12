# Ronda 12: 50 ideas de un jalón (12-dic-2026). PRE-REGISTRO (escrito antes de correr)

Datos:
- NQ 5 min RTH (Dukascopy 2019–26 ×1; NSX 2011–18 ×3).
- S&P, Dow y oro 5 min (2019–26).
- 34 acciones del Nasdaq-100, 5 min (2019–26).
- VIX diario (oct-2022–2026); bono y dólar diarios (2019–26).

Convenciones:
- Índice de vela: t = 0 es la de 9:30; 6 = 10:00; 30 = 12:00; 54 = 14:00; 66 = 15:00; 76 = 15:50–15:55. «Salida 15:55» = cierre de la vela 76.
- NQ: 1 MNQ = $2 por punto. Costo $3 por operación completa.
- Mantener posición de noche cuesta un swap de 6%/360 del nominal por noche, en largos y en cortos (prudente).
- Días FOMC: sin operación intradía en NQ 2019–26.
- Acciones: $10,000 por pierna; costo 0.03% por lado; se reportan $ por día.
- «Stop primero» si la misma vela toca stop y objetivo.

Criterio para pasar (igual que siempre):
1. t ≥ 2 en 2019–26.
2. Las dos mitades positivas.
3. Costos ×2 > 0.
4. |correlación diaria con el bot| < 0.3.
5. 2011–18 > 0 si hay datos. Sin datos de 2011–18: t ≥ 2.5.

Con 50 pruebas, por puro azar se esperan ~1–2 «aprobadas». Por eso toda aprobada pasa además una revisión de meseta: su parámetro principal ×0.67 y ×1.5 deben seguir positivos. Si no la pasa, no cuenta.

## D. Swing diario en NQ (entrada al cierre RTH y salida a cierres posteriores, salvo que se indique otra cosa)
- D1. IBS = (cierre − mínimo)/(máximo − mínimo) < 0.2 → compra; vende el siguiente cierre.
- D2. IBS > 0.8 → venta; cubre el siguiente cierre.
- D3. Martes de rebote: el lunes cierra bajo el viernes → compra al cierre del lunes; vende el martes.
- D4. 3 cierres bajistas seguidos → compra; sale en el primer cierre alcista (máx. 5 días).
- D5. Cierre en el 10% inferior del rango del día y sobre la media de 200 días → compra; vende el siguiente cierre.
- D6. «Doble 7» de Connors: cierre en mínimo de 7 días y sobre la media de 200 → compra; sale en un cierre de máximo de 7 días (máx. 10 días).
- D7. Semana bajista (viernes < viernes anterior) → compra el viernes; vende el lunes.
- D8. Donchian: cierre > máximo de 20 cierres → largo hasta un cierre < mínimo de 10. Espejo en corto.
- D9. Cierre < Bollinger inferior (20, 2) → compra; sale al cierre > media de 20 (máx. 10 días).
- D10. Día de rango > 2×ATR14 y cierre bajista → compra; vende el siguiente cierre.
- D11. Reversión clave: mínimo < mínimo de ayer y cierre > máximo de ayer → compra; vende el siguiente cierre.
- D12. 5 cierres alcistas seguidos → venta; cubre el siguiente cierre.
- D13. Retroceso en tendencia: la media de 5 cruza bajo la de 20 con el cierre sobre la de 200 → compra; vende a los 5 días.
- D14. RSI14 < 30 → compra; sale con RSI14 > 50 (máx. 15 días).
- D15. Cierre en el 10% superior del rango → largo solo de noche (cierre → apertura siguiente).

## I. Intradía en NQ
- I1. Empuje de apertura: vela 0 con |ret| > 0.1% → entra al cierre de la vela 0 en su dirección; stop en el otro extremo de la vela; salida en la vela 11.
- I2. Dirección de los primeros 15 min (velas 0–2) → entra al cierre de la 2; salida en la vela 29 (12:00); stop en el extremo de las primeras 3 velas.
- I3. ORB30 fallido: rompe el máximo de las 6 primeras velas después de las 10:00 y una vela cierra de vuelta dentro antes de las 11:00 → venta. Stop en el máximo del día; objetivo el mínimo del rango; salida 15:55. Espejo.
- I4. Reversión al TWAP (precio medio de las velas): desde las 11:00 (vela 18), cierre a > 0.6% del TWAP → apuesta a volver. Objetivo TWAP; stop 0.6% más allá; salida 15:55; 1 al día.
- I5. 5 velas seguidas en la misma dirección (desde la vela 6) → en contra; stop 0.3%; salida 6 velas después.
- I6. Vela de expansión: rango > 3× el promedio de las 12 anteriores (desde la vela 6) → a favor; stop en el otro extremo de la vela; salida 6 velas después.
- I7. Hora fuerte: signo de 14:00→15:00 (c53 → c65) → opera 15:00→15:55.
- I8. Desvanecer la mañana: si 9:30→12:00 se movió > 0.5% → en contra de 12:00 a 14:00; stop 0.5%.
- I9. Ruptura de las 14:00: después de la vela 54 rompe el máximo o el mínimo del día → a favor. Stop en el otro extremo de los últimos 30 min; salida 15:55.
- I10. Rango de la 1.ª hora (velas 0–11), solo si no se rompió antes de las 11:00: ruptura entre las 11:00 y las 15:00 → a favor. Stop a la mitad del rango; salida 15:55.
- I11. Rango 13:00–14:00 (velas 42–53): ruptura entre las 14:00 y las 15:30 → a favor; stop en el otro lado; salida 15:55.
- I12. Falla de mínimo: entre las 10:00 y las 11:00 marca nuevo mínimo del día y luego una vela cierra sobre el máximo de la anterior → compra; stop en el mínimo del día; salida 15:55. Espejo.
- I13. Hueco y sigue: hueco > 0.5% y a las 10:00 el cierre sigue más allá de la apertura en la dirección del hueco → a favor 10:00–15:55; stop en la apertura.
- I14. Hueco grande > 1% → en contra al cierre de la vela 0. Objetivo el cierre de ayer; stop 0.5% más allá; salida 12:00.
- I15. Ayer subió > 1% → largo 9:35–15:55; ayer bajó > 1% → corto. Stop 1%.
- I16. 1.ª hora > 1% → en contra desde las 10:30 (vela 12); stop en el extremo del día; salida 15:55.
- I17. A las 15:00, a menos de 0.1% del máximo del día → largo a 15:55. Espejo con el mínimo.
- I18. NQ supera al S&P 9:30→10:30 por > 0.2% → largo NQ 10:30–15:55; si se queda atrás por > 0.2% → corto.
- I19. Oro +0.5% de 9:30 a 10:30 → corto NQ 10:30–15:55; oro −0.5% → largo.
- I20. A las 12:00 NQ y Dow tienen signos distintos desde la apertura → contra NQ de 12:00 a 15:55.

## X. Señales de otros mercados (NQ de apertura a cierre al día siguiente, salvo que se indique otra cosa)
- X1. VIX sube > 15% en el día → largo NQ del cierre a 5 días.
- X2. VIX cierra > 30 → largo NQ del cierre a 5 días (no se encima con otra).
- X3. Bono sube > 1% en el día → largo NQ al día siguiente.
- X4. Dólar sube > 0.7% → corto NQ al día siguiente; baja > 0.7% → largo.
- X5. Oro sube > 1.5% en el día (RTH) → corto NQ al día siguiente.
- X6. S&P cierra en máximo de 52 semanas → largo NQ al día siguiente.
- X7. Semis (AMD, NVDA, AVGO, MU, AMAT, LRCX, QCOM, TXN, INTC, ADI) menos el resto de las 34, de 9:30 a 10:30: > +0.5% → largo NQ 10:30–15:55; < −0.5% → corto.
- X8. Ayer subieron a la vez NQ y VIX (más de 0 cada uno) → corto NQ al día siguiente.

## S. Corte transversal en las 34 acciones (neutral: 3 largos y 3 cortos de $10k)
- S1. Reversión de ayer: compra las 3 peores (cierre a cierre de ayer) y vende las 3 mejores; de 9:35 a 15:55.
- S2. Noche contra día (Lou-Polk-Skouras): por el hueco de hoy, compra las 3 con más hueco a la baja y vende las 3 con más hueco al alza; 9:35–15:55.
- S3. Impulso de la 1.ª media hora: compra las 3 mejores y vende las 3 peores de 9:30 a 10:00; 10:00–15:55.
- S4. Reversión de fin de día (Baltussen / Da): ranking por el retorno cierre de ayer → 15:30; compra las 3 peores y vende las 3 mejores; 15:30–15:55.
- S5. Misma media hora (Heston-Korajczyk-Sadka): ranking por el retorno promedio de 15:25–15:55 en los 20 días previos; compra las 3 mejores y vende las 3 peores en esa misma media hora.
- S6. Reversión semanal: ranking por 5 días; compra las 3 peores y vende las 3 mejores; mantiene 5 días, cierre a cierre (con swap).
- S7. Impulso 12-1 mensual: compra las 5 mejores y vende las 5 peores; rebalanceo al cierre del primer día de cada mes (con swap).
