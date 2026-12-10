# Ronda 6 — mercados nuevos (FX y oro en su propio horario). Pre-registro (10-dic-2026, antes de bajar los datos)

## Datos
- HistData de 1 minuto 2011–2026 para EURUSD, GBPUSD y XAUUSD, agregados a 5 min.
- En FX, HistData usa hora EST fija (UTC−5, sin horario de verano). Se convierte a hora de Londres y de Nueva York con sus horarios de verano.

## Costos y tamaño
- FX: 1 lote ($10 por pip). Costo de ida y vuelta: EURUSD 1.0 pip y GBPUSD 1.5 pips (spread + comisión de FTMO, conservador). Vecino de costos: ×2.
- Oro: 1 lote = 100 oz. Costo $0.40 por oz ida y vuelta. Resultado en $ por lote.
- Nunca se mantiene nada en fin de semana.

## Estrategias
- **G1 Ruptura de Londres** (EURUSD y GBPUSD por separado):
  - Rango asiático 00:00–07:00 hora de Londres.
  - Orden de entrada en ambos lados de 07:00 a 12:00. Stop al otro lado del rango; salida a las 16:00 de Londres.
  - Una operación por día. Si una vela rompe los dos lados, cuenta como pérdida del rango completo.
  - Vecinos: el rango termina a las 06:00 y a las 08:00.
- **G2 ORB de 30 min en la apertura de Londres** (EURUSD y GBPUSD):
  - Rango 08:00–08:30 de Londres. Entrada en la ruptura hasta las 12:00, stop al otro lado, salida 16:00.
  - Vecinos: rangos de 15 y 60 min.
- **G3 ORB del oro en la apertura de COMEX** (pendiente de la ronda A1-COMEX):
  - Rango 08:20–08:50 Nueva York. Ruptura hasta las 12:00, stop al otro lado, salida 13:25 (antes del cierre de COMEX).
  - Vecinos: rangos de 15 y 60 min.

## Criterio para ACEPTAR (por estrategia y mercado)
1. t ≥ 2 en 2019–26.
2. 2011–18 > 0.
3. > 0 con costos ×2.
4. |correlación diaria con el bot| < 0.3.
5. Meseta: los dos vecinos con el mismo signo y al menos la mitad del central.

Son 5 pruebas centrales (G1 ×2, G2 ×2, G3), así que esperamos ~0.1 falsos positivos con t ≥ 2. Además se exigen las dos épocas.
