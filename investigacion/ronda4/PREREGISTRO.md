# Ronda 4 de estrategias — pre-registro (10-dic-2026, escrito antes de correr)

Datos: Nasdaq-100 5 min 2019–26 (Dukascopy) y 2011–18 (HistData ×3); S&P 500 5 min 2019–26; 34 acciones del Nasdaq-100 5 min 2019–26.
1 MNQ ($2/pt) por estrategia de índice. Costo $3 ida y vuelta por pierna; swap CFD 6%/360 del nocional por noche.
Nunca se mantiene nada en fin de semana (regla de la cuenta FTMO Standard): todo se cierra el viernes a las 15:55.
«Cierre» = cierre de la vela de las 15:50–15:55 (el bot opera ahí, no en la subasta).

## Estrategias y variantes (no se agregan otras después de ver resultados)
- **E1 RSI(2) de Connors** (reversión diaria):
  - Compra al cierre si RSI(2) < 10 y el cierre > media de 200 días.
  - Vende al cierre cuando el cierre > media de 5 días, a los 5 días, o el viernes.
  - Vecinos: umbral 5 y 15; salida con media de 3 y de 10.
- **E2 Tendencia diaria expresada en el día** (momentum de serie de tiempo, Moskowitz-Ooi-Pedersen 2012):
  - Dirección = signo del retorno de 20 días hasta el cierre de ayer.
  - Opera de la apertura (9:30) al cierre (15:55).
  - Vecinos: 10 y 60 días.
- **E3 Spread NQ–S&P dentro del día** (valor relativo):
  - d = retorno del NQ desde la apertura − β × retorno del S&P desde la apertura. β es la regresión de retornos diarios de 60 días, sin el día de hoy.
  - Entra cuando |d| > 2 σ, con σ = desviación de d a esa hora en los 20 días previos. Se apuesta a que d vuelve a 0: largo una pierna, corto la otra, con nocional neutral a β.
  - Sale cuando d cruza 0 o a las 15:55. Una entrada por día, desde las 10:00.
  - Vecinos: 1.5 σ y 2.5 σ. Solo 2019–26 (no hay S&P 2011–18 de 5 min).
- **E4 Adelanto de los gigantes:**
  - Si en la vela de 5 min las 7 más grandes (AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA) suben en promedio más que el NQ por > 0.15%, largo NQ la vela siguiente. Lo contrario para corto. 10:00–15:50.
  - Vecinos: 0.10% y 0.20%. Solo 2019–26.
- **E5 ORB de 5 min en acciones en juego** (Zarattini-Barbon-Aziz 2024), universo de 34 acciones:
  - Cada día, las 3 con mayor volumen relativo de la 1.ª vela (contra el promedio de 14 días) y ≥ 100%.
  - Dirección de la 1.ª vela (sin operar si es doji); entrada stop al máximo o mínimo de esa vela.
  - Stop al 10% del ATR de 14 días; salida a las 15:55. Riesgo fijo de $100 por operación. Costo: 0.05% del nocional por lado.
  - Vecinos: top 1 y top 5. Solo 2019–26.

## Criterio para ACEPTAR (todas)
1. t ≥ 2 en 2019–26.
2. 2011–18 > 0. Si no hay datos de 2011–18: t ≥ 2.5 y las dos mitades de 2019–26 > 0.
3. > 0 con costos ×2.
4. |correlación diaria con el bot| < 0.3.
5. **Meseta:** los dos vecinos con el mismo signo y al menos la mitad del resultado central.

Si alguna pasa, se mete al simulador FTMO con el bot (`ftmo_plan_intradia.py`) antes de proponerla. Al bot solo entra con el «sí» de Matheus y AUDIT de Neon.
