# Rescate: segunda mirada a TODO lo descartado (12-dic-2026). PRE-REGISTRO (escrito antes de correr)

Pedido de Matheus: no dejar sin revisar nada que pudiera ser una ventaja real.

Método:
1. Inventario de las ~96 ideas descartadas (rondas 1–12, laboratorio de noviembre, SERCHCJ e ICT).
2. Se clasifican:
   - **Muerta:** t ≤ 1 en su muestra principal, negativa, o ya falló una confirmación.
   - **Casi:** t ≥ 1.2 en alguna muestra y del mismo signo en la otra, o falló un solo criterio.
3. Cada «casi» se re-prueba con **datos que nunca se usaron para ella**:
   - 7 índices mundiales HistData 2011–26 (S&P 500 2011–18 incluido, que es nuevo).
   - Las reglas son las mismas, en % del precio.

## Inventario
**Muertas (no se re-prueban):**
- Tendencia diaria de 20 días; spread NQ–S&P; adelanto de los 7 gigantes.
- ORB de acciones en juego; NR7; Londres EURUSD/GBPUSD (ruptura y ORB); ORB del oro COMEX; bitcoin.
- P5 al revés (ya falló en S&P y Dow); J1 y J2 (SERCHCJ); BPR/ICT (mejor de 30 variantes, t 1.1, azar).
- FORB-MR, TWAP-MR, GAP-MR; rROD en NQ y oro; P2 apertura europea; P4 pre-feriado; P6 VWAP de tendencia.
- Volumen y rebote (13 indicadores); cruce de EMAs de 5/15 min; escalones, rangos de 45–90 min, EMA 200, objetivo fijo, rachas.
- GEX, DIX, Stocktwits, curva VIX, flujos obligados, amplitud, modelo con contexto.
- CPI, datos de las 10:00, silencio de la Fed, GPR, EPU.
- Ronda 10: los 16 mercados, salvo DAX y WTI.
- Ronda 11: tamaño por volatilidad, área de valor, regla del 80%, signos.
- Ronda 12: D2, D7, D8, D9, D11, D12, D15, I2–I5, I7–I12, I14–I17, I19, I20, X2–X6, X8, S1–S7.

**«Casi» que NO se pueden re-probar con datos nuevos aquí** (quedan en sombra o necesitan datos):
- P3 pre-Fed (t 1.34; solo EE. UU.; la literatura dice que murió en 2015).
- P7 y X1, VIX (t 1.70 / 1.03; VIX solo de EE. UU.).
- X7 semis e I18 NQ vs S&P (requieren pares de EE. UU.; I18 además correlaciona 0.37 con el bot).
- Capas del bot: día interior, override de gap, 7/7/6, manga P8, COT/VIX9D/NFP en sombra. Se miden en vivo.
- Delta real del NQ (necesita datos pagados).
- DAX ORB (ya en prueba hacia adelante hasta jun-2027).
- WTI ORB t 1.3 y oro ORB t 1.5 (un solo mercado cada uno).

**«Casi» que SÍ se re-prueban ahora (14):**
- Diarias, en los 7 índices (barra de 17:00 a 17:00 como `mundo.py`):
  - R1 martes de rebote (D3; 2011–18 t 2.09).
  - R2 cierre en el 10% bajo sobre MA200 (D5; t 3.14).
  - R3 doble 7 (D6).
  - R4 día de rango > 2 ATR bajista (D10).
  - R5 MA5 cruza bajo MA20 en tendencia (D13).
  - R6 RSI14 < 30 (D14).
  - R7 RSI(2) de Connors: RSI2 < 10 sobre MA200 → compra; sale con cierre > MA5 (máx. 10 días).
- Intradía, en las sesiones de contado de S&P 500, DAX, CAC 40, FTSE 100 y Nikkei 225 (hora del archivo = NY, verificada en la ronda 10; Hang Seng y ASX fuera porque no hay sesiones completas verificadas):
  - R8 P8 reversión de las últimas 3 h (contra el signo del mismo tramo de ayer).
  - R9 F3 ruptura del rango del mediodía (12 velas desde el 38.5% de la sesión).
  - R10 I6 vela de expansión.
  - R11 I1 empuje de la 1.ª vela (2011–18 t 2.01).
  - R12 I13 hueco > 0.5% y sigue.
  - R13 cruce de EMAs 4/8/16 en velas de 60 min, solo de día.
  - R14 día interior: ORB 30 min genérico (stop al otro lado, salida al cierre) solo en días interiores vs el resto (diferencia).

Costos: 0.02% por operación completa en índices; swap 6%/360 por noche calendario en las diarias. Las reglas son las de la idea original, adaptadas en % y a la longitud de cada sesión.

**Pasa si se cumplen las tres:**
1. El promedio de los mercados es positivo en 2011–18 Y en 2019–26.
2. Al menos 5/7 (diarias) o 4/5 (intradía) mercados positivos.
3. t ≥ 2 del promedio en todo el periodo.

Se esperan ~0.3 aprobadas por azar con 14 pruebas.
