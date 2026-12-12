# Módulo DAX — diseño para integrarlo al bot (NO activado)

Estado: candidato de la ronda 10 (`investigacion/ronda10/RESULTADO.md`). Para activarlo hace falta: segunda fuente de datos OK, spread medido, demo de ~2 semanas, auditoría de Neon y el «sí» de Matheus.

## Lo que ya está (rama `dax-modulo`)
- `dax/dax.py`: reglas puras (sin MetaTrader): `niveles`, `simular` (backtest de un día), `ordenes` (qué debe tener el bot en vivo), `lotes`.
- `dax/test_dax.py`: 6 pruebas (rango, compra, break even, stop, ambos lados, sacudida, lotes).
- `dax/paridad.py`: en 3,921 días de HistData, `simular` = backtest de la ronda 10 en el 100% de los días.

## Integración propuesta (para enero, con laptop) — revisada por AUDIT_001 (pregunta 4)
1. **UN solo proceso para los dos mercados** (no dos corridas encimadas): una corrida larga en el runner propio `azure-mx` (los runners propios aceptan trabajos de varias horas) desde las 2:55 NY hasta las 16:05 NY, lunes a viernes. Ese único proceso maneja el DAX (3:00–11:30 NY) y el Nasdaq (9:30–16:00 NY). Así solo un proceso escribe `estado_*.json` y `bitacora_*.csv` (sin choques 409 en la API de GitHub) y el freno diario se calcula una sola vez sobre el equity de la cuenta completa (`account_info().equity`, que ya incluye las posiciones de los dos mercados).
2. El arranque de las 9:45 NY (cron-job.org) y el vigía quedan como respaldo: si encuentran viva la corrida larga, no hacen nada (la `concurrency` del flujo ya lo garantiza); si murió, relanzan y el bot retoma las posiciones abiertas del DAX por su `magic`/comentario.
3. **Órdenes:** a las 9:15 Fráncfort, compra stop en el alto y venta stop en el bajo con su stop atado; al llenarse una, cancelar la otra. BE a +0.25% y sacudida 0.6% revisados cada vela con `dax.ordenes()`; cierre a las 17:25.
4. **Tamaño:** nocional = $200k × (MNQ base del día / 6) → lotes con `dax.lotes()`; el valor del punto se lee de la plataforma (`trade_tick_value`).
5. **Riesgo compartido:** el colchón del freno = max(0.4% del capital, $60 por unidad abierta) y el tope de 2× cuentan DAX + Nasdaq juntos; el Nasdaq abre con el espacio que dejó el flotante del DAX en ese momento.
6. **Días festivos:** calendario de Xetra para el DAX y el de EE. UU. para el Nasdaq.
7. **Noticias (fondeada Standard):** revisar la lista restringida de FTMO para GER40.
8. **Bitácora:** estrategia `dax`; cada noche se compara lo hecho contra `dax.simular()` con las velas del servidor.
