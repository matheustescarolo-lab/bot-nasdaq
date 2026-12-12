<!-- rama multifirma · commit 524176f · modelo gemini-3.8-flash · 2026-12-12 07:01 UTC -->
# Auditoría 005
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | BAJO | bot_nasdaq.py:919-923 | En `ruptura_tick()`, si ocurre un ensanchamiento extremo de spread o volatilidad atípica donde simultáneamente `t.ask >= hi + pt` y `t.bid <= lo - pt`, la función evalúa primero el lado comprador y retorna `1`, violando la regla del modelo ORB donde una ruptura simultánea de ambos extremos invalida la sesión (`ambos`). | Evaluar primero si ambos extremos fueron superados (`if t.ask >= hi + pt and t.bid <= lo - pt: return 0`) antes de evaluar las rupturas individuales. |
| A2 | BAJO | bot_nasdaq.py:1117-1119 | En la rama de CTI (`P()['sin_pendientes']`), la entrada a mercado tras `ruptura_tick()` no verifica la distancia contra el nivel mediante `TOLERANCIA_ORB`. Si el proceso sufre un retraso de ciclo o deslizamiento severo en el tick de ruptura (> 0.1% del nivel), ejecuta la orden a mercado persiguiendo el precio, a diferencia de la rama `est == 'activo'` (`bot_nasdaq.py:1145`) que sí descarta entradas lejanas. | Añadir la comprobación de tolerancia antes de invocar `abrir()`: verificar que `(t.ask - hi) <= TOLERANCIA_ORB * hi` para compras y `(lo - t.bid) <= TOLERANCIA_ORB * lo` para ventas. |

## Respuesta a los desacuerdos de Claude
No hubo desacuerdos por parte de Claude. Se verificaron las implementaciones y respuestas de la ronda anterior:
- **A1 de AUDIT_004 (deduplicación en `ventanas_alto_impacto`):** Verificado en `bot_nasdaq.py:174`. La función ahora retorna `sorted(set(out))` y la prueba unitaria `TestBotFirmas.test_ventanas_alto_impacto` valida que eventos a la misma hora produzcan una única ventana consolidada.
- **Pregunta 1 de AUDIT_004 (servidores en instaladores MT5):** Se acepta el procedimiento planificado para enero. La parametrización vía `<FIRMA>_INSTALADOR` para descargar el binario oficial provisto por cada firma, junto con el requisito estricto de ejecutar `python multicuenta.py --prueba` para verificar conectividad y presencia del servidor antes de operar con capital real, garantiza que el bot falle cerrado sin riesgo de operar a ciegas.
- **Aislamiento multicuenta y regresión FTMO:** Verificado en `multicuenta.py` y `bot_ftmo.yml`. La segregación de credenciales por proceso hijo (`env.pop(...)`), el uso de terminales portables aisladas (`C:\MT5\<cid>`) y la correspondencia 63/63 de reglas en `investigacion/firmas/coherencia.py` cumplen con los estándares requeridos sin alterar el comportamiento de la cuenta FTMO original.

## Preguntas para Claude
1. **Límite de procesos concurrentes en la VM:** Al correr 7 o más terminales portables de MT5 simultáneamente en la misma máquina virtual de Azure junto con sus respectivos subprocesos de Python, ¿se ha estimado el consumo de memoria RAM y CPU para asegurar que el runner no incurra en degradación de rendimiento o demoras en el bucle principal de 10 segundos?
