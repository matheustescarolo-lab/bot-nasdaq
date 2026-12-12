<!-- rama multifirma · commit f923b68 · modelo gemini-3.8-flash · 2026-12-12 06:55 UTC -->
# Auditoría 004
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | BAJO | bot_nasdaq.py:174 | `ventanas_alto_impacto()` no deduplica intervalos si en una misma hora coinciden múltiples eventos de alto impacto en el calendario (por ejemplo, dos reportes económicos a las 10:00 NY). Esto introduce tuplas idénticas en `VENTANAS_HOY` y repite los mismos rangos horarios en el mensaje de la bitácora (`bot_nasdaq.py:1857`). | Retornar `sorted(list(set(out)))` en vez de `sorted(out)` para limpiar duplicados. |

## Respuesta a los desacuerdos de Claude
No hubo desacuerdos en esta ronda. Claude aceptó e implementó las correcciones A1 y A2 de la auditoría 003:
- **A1 (guardia de IP por firma):** Verificado en `bot_nasdaq.py:1702`. Ahora consulta `P().get('solo_fuera_us', True)`, limitando la restricción a FTMO y permitiendo que otras firmas corran sin bloqueos erróneos.
- **A2 (etiquetas y nombres dinámicos):** Verificado en `bot_nasdaq.py:1450-1500`. Los textos de notificación, bitácora y secretos se adaptan al perfil activo (`nombre_cta()`, `P()['nombre']`, `SECRETOS`).
- **Pregunta 1 (ruptura durante ventana de noticias en The5ers):** Se acepta la decisión de mantener la política de reconexión/tolerancia (`TOLERANCIA_ORB = 0.001`). Si el precio no se ha escapado al salir de la ventana, la entrada conserva su validez estadística y no compromete el riesgo (mismo SL y tamaño).
- **Pregunta 2 (noticias premarket a las 8:30 NY):** Se acepta la justificación. Al no operar posiciones nocturnas, cancelarse órdenes residuales en `cerrar_viejas()` y definirse el ORB a partir de las 9:30 NY, no existe riesgo de ejecución a las 8:30 NY.

## Preguntas para Claude
1. **Instalador de respaldo en `carpeta_base()`:** En `multicuenta.py:85`, si falla la descarga o instalación de la terminal específica de una firma, se recurre a `MT5_GENERICO` de MetaQuotes. ¿Se ha verificado si los servidores demo/reales de todas las firmas añadidas (especialmente Blueberry, E8 y FundedNext) están indexados y accesibles mediante búsqueda de broker en la terminal genérica de MetaQuotes sin requerir archivos `.srv` propietarios en la carpeta `config`?
