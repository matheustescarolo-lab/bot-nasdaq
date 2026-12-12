# Sombra (no opera)
- **D4** (`d4_sombra.py`): cada sábado, después de bajar los precios de Tickmill (flujo «Exportar historia USTEC»), anota qué habría hecho D4. Autorizado por Matheus el 12-dic-2026.
  - Regla: versión estricta de `investigacion/rescate/confirmar3.py`, sin fin de semana.
  - Resultados: `d4_resumen.md` y `d4_operaciones.csv`.
- **Control de ejecución (12-dic-2026):** Tickmill 2025-07→2026-12 frente a la simulación con Dukascopy, mismas fechas.
  - 17 de 17 operaciones coinciden; correlación 0.977.
  - Tickmill sale $28 mejor por operación (spread real medio 0.72 pts).
  - Dukascopy tiene 3 señales extra por diferencias mínimas de precio en el «tercer cierre bajista».
