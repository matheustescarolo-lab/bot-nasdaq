# Ronda 7 — bitcoin en la apertura de Nueva York. Pre-registro (10-dic-2026, antes de bajar los datos)

## Datos y costos
- **Datos:** BTC-USD de 5 min (Coinbase, API pública; Binance bloquea las IPs de EE. UU. de GitHub), 2018–2026, recortado a 9:30–16:00 NY (78 velas por día hábil de EE. UU.).
- **Escala:** cada día los precios de BTC se escalan por (cierre de ayer del NQ / cierre de ayer de BTC). Así, las reglas del bot en dólares (break even $150/MNQ, escalones, etc.) se aplican al mismo % y el resultado queda en «1 MNQ equivalente» de nocional.
- **Costos de FTMO en cripto:** comisión 0.0325% por lado (anuncio de FTMO, jul-2025) + spread.
  - Central: 0.10% del nocional ida y vuelta.
  - Vecino de costos: 0.20%.
- **Apalancamiento:** cripto 1:3.3 en Standard. 1 MNQ equivalente (~$40–50k) cabe de sobra.

## Estrategias (reglas del bot sin cambios: `orb_x` y `ruido_x` de reglas.py, filtro de caída medido en BTC)
- **H1 ORB de 30 min en BTC** a las 9:30 NY.
- **H2 Zona de ruido en BTC** a las 9:30 NY.

No hay vecinos de parámetros: son las reglas congeladas del bot. La meseta se revisa con el costo ×2.

## Criterio para ACEPTAR
No hay una época larga fuera de muestra (solo 2018), así que el criterio es más exigente:
1. t ≥ 2.5 en 2019–26.
2. Las dos mitades > 0.
3. 2018 > 0.
4. > 0 con costos ×2.
5. |correlación diaria con el bot| < 0.3.
