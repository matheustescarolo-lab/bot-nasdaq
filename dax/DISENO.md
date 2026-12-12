# Módulo DAX — diseño para integrarlo al bot (NO activado)

Estado: candidato de la ronda 10 (`investigacion/ronda10/RESULTADO.md`). Para activarlo hace falta: segunda fuente de datos OK, spread medido, demo de ~2 semanas, auditoría de Neon y el «sí» de Matheus.

## Lo que ya está (rama `dax-modulo`)
- `dax/dax.py`: reglas puras (sin MetaTrader): `niveles`, `simular` (backtest de un día), `ordenes` (qué debe tener el bot en vivo), `lotes`.
- `dax/test_dax.py`: 6 pruebas (rango, compra, break even, stop, ambos lados, sacudida, lotes).
- `dax/paridad.py`: en 3,921 días de HistData, `simular` = backtest de la ronda 10 en el 100% de los días.

## Integración propuesta (para enero, con laptop)
1. **Horario:** una corrida nueva del flujo del bot a las 2:55 NY (8:55 Fráncfort), lunes a viernes de bolsa alemana, que dure hasta las 11:35 NY. Se encima con la corrida del Nasdaq de las 9:45 NY: las dos deben compartir el mismo freno de pérdida diaria (FTMO mide la cuenta entera).
2. **Órdenes:** a las 9:15 Fráncfort, compra stop en el alto y venta stop en el bajo (como el ORB del Nasdaq con pendientes), con su stop atado; al llenarse una, cancelar la otra. BE a +0.25% y sacudida 0.6%, revisados cada vela; cierre a las 17:25.
3. **Tamaño:** nocional = $200k × (MNQ base del día / 6) → lotes de GER40.cash con `lotes()`. Se verifica el valor del punto en la plataforma (`trade_tick_value`) antes de usarlo.
4. **Riesgo compartido:** el colchón del freno y el tope de 2× cuentan las posiciones del DAX y del Nasdaq juntas; si el DAX ya perdió en el día, el Nasdaq arranca con menos espacio (como en `ftmo_dax.py`).
5. **Días festivos:** calendario de Xetra (no el de EE. UU.).
6. **Noticias (fondeada Standard):** revisar si la lista de noticias restringidas de FTMO afecta a GER40 a las 9:15.
7. **Bitácora:** estrategia `dax` en la misma bitácora; comparación diaria contra `simular` con las velas del servidor.
