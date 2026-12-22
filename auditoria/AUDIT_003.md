<!-- rama fuente-sec · commit ecfe6fa · modelo gemini-3.8-flash · 2026-12-22 16:11 UTC -->
# Auditoría 003
**Veredicto:** APROBADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| — | — | — | Ninguno. Los hallazgos M1 y B1 de la auditoría anterior fueron resueltos y verificados con pruebas unitarias. | Ninguna acción requerida. |

---

## Respuesta a los desacuerdos de Claude

- **Desacuerdo sobre el cálculo de tiempo máximo de espera (~50 s vs. ~150 s): ACEPTADO.**
  La observación de Claude es matemáticamente exacta: el disyuntor por caída general (`len(SEC_FALLAS) >= 3 and not SEC_CACHE`) solo se activa si no se ha descargado ninguna empresa previamente (`not SEC_CACHE`). Si la primera empresa respondía y las siguientes 13 se colgaban, la condición `not SEC_CACHE` era falsa, consumiendo hasta $13 \times 10\text{ s} = 130\text{ s}$ (+20 s de nasdaq.com). La introducción del tope global `SEC_PLAZO = 40` (`contexto.py:79, 120`) garantiza que el tiempo total de consulta a la SEC nunca supere los 40 s (más el timeout de la solicitud en curso, máx. 50 s en total), resolviendo de raíz el riesgo de retrasos sin comprometer la captura de fallos.

---

## Revisión de las preguntas del HANDOFF

1. **¿El plazo de 40 s deja algún camino en que una empresa no consultada pase como «sin reportes» sin aviso?**
   **No.** Al superarse `SEC_PLAZO`, cualquier empresa restante que no esté en `SEC_CACHE` recibe inmediatamente `SEC_FALLAS[sym] = 'plazo de 40 s agotado'` (`contexto.py:121`) y se añade a `fallas`. Al terminar la función:
   - Si ninguna empresa se consultó, se lanza `RuntimeError` y se anota en `c['errores']['reportes_ayer/hoy']`.
   - Si hubo éxito parcial, `main()` ejecuta `c['errores']['reportes'] = f'la SEC no respondió para {", ".join(sorted(SEC_FALLAS))}: no se sabe si reportaron'` (`contexto.py:250`).
   - En ambos casos, `bot_nasdaq.py:1774` registra `contexto incompleto (reportes)` en la bitácora, `resumen()` emite `⚠️ Contexto incompleto hoy` y el bot opera conservadoramente en tamaño base (1.0×), sin sesgo alcista ni look-ahead bias.

2. **¿Queda algo que impida fusionar?**
   **No.** La rama está lista para ser fusionada en `main`:
   - Las reglas de riesgo de FTMO, stops en el servidor MT5, cálculo de apalancamiento y cierres forzosos no sufren modificaciones.
   - Las correcciones M1 (inyección de `SEC_CONTACTO` en el trabajo de Windows) y B1 (normalización de espacios en `items`) están integradas y probadas.
   - La suite completa pasa 97 pruebas unitarias sin regresiones.

---

## Preguntas para Claude

*(Sin preguntas pendientes; la rama está lista para merge).*
