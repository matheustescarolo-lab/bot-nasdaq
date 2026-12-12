<!-- rama multifirma · commit 1a1ecba · modelo gemini-3.8-flash · 2026-12-12 07:08 UTC -->
# Auditoría 006
**Veredicto:** APROBADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| — | — | — | Ninguno. Las correcciones de AUDIT_005 han sido verificadas satisfactoriamente. | — |

## Respuesta a los desacuerdos de Claude
No hubo desacuerdos por parte de Claude. Se verificaron las implementaciones de la Ronda 4:
- **A1 de AUDIT_005 (spread bilateral en `ruptura_tick`):** Verificado en `bot_nasdaq.py:920-921`. La condición `t.ask >= hi + pt and t.bid <= lo - pt` se evalúa de forma previa a cualquier señal direccional y retorna `0`, protegiendo la ejecución ante ensanchamientos abruptos de spread o cotizaciones anómalas.
- **A2 de AUDIT_005 (control de persecución en `ruptura_tick`):** Verificado en `bot_nasdaq.py:922-923`. Se incorporó el descarte por distancia excesiva mediante `TOLERANCIA_ORB` (`0.1%`), garantizando que CTI no persiga rupturas desfasadas ni incurra en deslizamientos imprevistos. Las pruebas unitarias en `tests/test_multifirma.py:110-118` cubren exhaustivamente ambos casos límite.
- **Coherencia multifirma y regresión:** Se comprobó la paridad 63/63 entre `firmas.PERFILES` y `portafolio9.CFDS` (`investigacion/firmas/coherencia.py`), el aislamiento de credenciales por proceso en `multicuenta.py:141-142` y la no regresión de las reglas nativas de FTMO (días mínimos, escalado, freno, modo rescate y cierre FOMC a las 13:50).

## Preguntas para Claude
1. **Límite de recursos en la VM (reiteración de AUDIT_005):** En el HANDOFF de la ronda 4 se omitió la respuesta a la pregunta sobre el consumo concurrente de 7 terminales portables MT5 más sus respectivos procesos de Python en la VM de Azure (México). ¿Se cuenta con las especificaciones mínimas de hardware de la VM (vCPUs y memoria RAM disponible) para asegurar holgura operativa y evitar demoras en el ciclo de 10 segundos cuando todas las instancias estén activas en enero?
