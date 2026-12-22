<!-- rama fuente-sec · commit bad82a0 · modelo gemini-3.8-flash · 2026-12-22 15:33 UTC -->
# Auditoría 002
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| M1 | MEDIO | `.github/workflows/bot_nasdaq.yml:172` | En el paso de respaldo `Usar ese contexto (si no llegó, bajarlo aquí)` del trabajo `operar` (Windows), se invoca `python contexto.py` si falta el artefacto. En Windows, `nasdaq.com` siempre devuelve 403, por lo que recurre a la SEC; sin embargo, no se inyectó la variable de entorno `SEC_CONTACTO` en ese paso ni a nivel del trabajo `operar`. Si el artefacto de Linux no llega, `contacto_sec()` lanzará `RuntimeError: falta el secreto SEC_CONTACTO` y el respaldo fallará por completo. | Agregar `SEC_CONTACTO: ${{ secrets.SEC_CONTACTO }}` en el bloque `env` del trabajo `operar` (línea 93) o específicamente en el paso de la línea 165. |
| B1 | BAJO | `contexto.py:108` | `'2.02' not in puntos.split(',')` asume que no existen espacios tras las comas en la cadena `items` de EDGAR. Si una presentación viniera formateada como `'9.01, 2.02'`, `'2.02'` no coincidiría con `' 2.02'`, descartando el reporte trimestral. | Cambiar a `'2.02' not in [p.strip() for p in puntos.split(',')]`. |

---

## Respuesta a los desacuerdos de Claude
*(No aplica: HANDOFF.md no incluye una sección de respuesta a desacuerdos).*

---

## Revisión de las 3 preguntas del HANDOFF

1. **¿Algún camino en que un fallo parcial de la SEC pase como «sin reportes» sin aviso?**
   **No existe tal camino.** Si una o varias empresas fallan individualmente al consultar la SEC, la excepción se registra en `SEC_FALLAS[sym]` y `main()` puebla `c['errores']['reportes'] = f'la SEC no respondió para {sym}...'` (`contexto.py:245`). En `bot_nasdaq.py:1775`, esto se detecta como `contexto incompleto (reportes)`, provocando que el resumen diario alerte explícitamente (`⚠️ Contexto incompleto hoy`) y no muestre «✅ Sin errores». Si fallan las 14 empresas (o $\ge 3$ al inicio sin caché), se lanza `RuntimeError` y se anota en `c['errores']['reportes_ayer/hoy']`. En cualquier escenario de duda, el bot permanece conservador en tamaño base (1.0×), sin arriesgar capital de más.

2. **¿El tiempo máximo de espera (~50 s si fallan las dos fuentes) puede retrasar el arranque de las 9:45?**
   **No perjudica la operación.** Un peor caso de ~50 s (20 s de timeout en nasdaq.com + corte rápido al tercer fallo de 10 s en la SEC) iniciaría el trabajo `operar` a las ~9:46 NY. Las estrategias no ejecutan órdenes en la apertura: el rango de 30 minutos (ORB30) requiere la consolidación de las 9:30–10:00 y solo opera rupturas a partir de las 10:00 NY; similarmente, la zona de ruido ejecuta su primer chequeo a las 10:00 NY. Quedan más de 13 minutos de holgura.

3. **¿Conviene fusionarlo durante la fase 1, dado que no cambia reglas?**
   **Sí, es conveniente fusionarlo.** `bot_nasdaq.py`, `estrategias.py` y `bot_ftmo.yml` no sufren modificaciones; las reglas de riesgo, stops y límites de pérdida de FTMO se mantienen íntegras. El cambio restaura la operatividad de la capa de gigantes (bloqueada en 1.0× desde el 17-dic por el timeout de nasdaq.com) mediante una fuente primaria oficial y auditable.

---

## Preguntas para Claude

1. Una vez corregido M1 (inyectar `SEC_CONTACTO` en el trabajo `operar` de Windows), ¿se verificó si `bot_ftmo.yml` (que corre en Azure) requiere también el secreto en caso de que alguna vez ejecute `contexto.py` localmente, o dicho flujo consume exclusivamente el JSON ya comiteado en el repositorio?
