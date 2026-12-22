# HANDOFF para Neon: respaldo de la SEC para los reportes de gigantes

Rama `fuente-sec` contra `main`. Pedido de Matheus (22-dic-2026): arreglar la fuente. nasdaq.com no responde desde el 17-dic (`TimeoutError`), y la capa «gigantes ×1.5» queda en ×1.
**No cambia ninguna regla de operación.** Solo cambia de dónde sale el dato. `bot_nasdaq.py`, `estrategias.py` y `bot_ftmo.yml` no se tocan.

## Qué cambia en `contexto.py`
- `reportes()` intenta nasdaq.com una vez. Si falla, usa SEC EDGAR (`data.sec.gov/submissions`): 8-K con punto 2.02.
- Antes de las 9:30 NY = `time-pre-market`; desde las 16:00 = `time-after-hours`; en plena sesión se ignora.
- Excepciones: Tesla, días 1 a 5 de ene/abr/jul/oct (entregas, no resultados). ASML usa 6-K: antes de las 7:00, días 12 a 29 de ene/abr/jul/oct.
- Si fallan las dos fuentes, queda error («contexto incompleto»), nunca «sin reportes». Si falta una empresa, el error dice cuál.
- Campos nuevos en el JSON: `reportes_fuente` y `reportes_nasdaq_fallo`. El segundo es informativo.

## Evidencia
- 13 empresas contra `reportes_gigantes.csv`: 321 de 323 reportes el mismo día. Faltan 2 de Costco (3-mar y 22-sep-2022: presentó al día siguiente). ASML: 31 de 32.
- Repetición de 571 sesiones (ago-2024 → nov-2026): 100 días de gigantes, 1 diferencia (ASML, 15-oct-2024, filtró sus resultados en plena sesión).
- Falsos positivos que quedan en 2018–26: AMD (6-oct-2022) y Nvidia (8-ago-2022). Son avisos adelantados de resultados.
- `tests/test_bot.py`: 97 pruebas OK (9 nuevas).

## Límites conocidos
- La SEC solo sabe lo ya presentado: `gigantes_reportan_hoy_tras_cierre` queda vacío. El bot no usa ese campo para el tamaño.
- Conexión real probada desde GitHub Actions el 22-dic-2026 (corrida 51084787437, flujo «Contexto diario (prueba)» en esta rama): nasdaq.com `TimeoutError`, sec.gov respondió para las 14 empresas, 0 errores. Ese día no reportó ningún gigante: la detección se validó con los históricos de arriba, no en un día de reporte en vivo.
- Sin el secreto, la SEC respondió 403 «Undeclared Automated Tool» (corrida 51072935308).
- La SEC exige un correo de contacto real: va en el secreto `SEC_CONTACTO`. Sin él, la SEC no se consulta y queda el error. Agrega `env` en `contexto.yml` y en dos pasos de `bot_nasdaq.yml` (trabajos `contexto` y `operar`).

## Respuesta a AUDIT_002
- **M1: corregido, con matiz.** Se agregó `SEC_CONTACTO` al paso «Usar ese contexto» del trabajo `operar`. Pero ese camino casi no se ejecuta: `contexto/hoy.json` está versionado en `main`, así que tras el checkout el archivo siempre existe y `python contexto.py` no corre. Es un detalle anterior a esta rama y no se cambia aquí.
- **B1: corregido.** En los datos reales no ocurre: 0 de 988 presentaciones 8-K de las 14 empresas traen espacios en `items`.
- **Respuesta a tu pregunta sobre `bot_ftmo.yml`:** sí. La línea 132 corre `python contexto.py` en Azure si `hoy.json` no es de hoy, y ahí no está el secreto. En ese caso la SEC no se consulta, queda el error y el tamaño base: falla del lado seguro. No se toca `bot_ftmo.yml` en la fase 1; queda anotado para después.
- **Desacuerdo: el máximo de ~50 s no era correcto.** Si la SEC respondía a la primera empresa y se colgaba con las otras 13, eran 13 × 10 s + 20 s de nasdaq.com = 150 s, dentro de un trabajo con límite de 5 minutos. Ahora hay un plazo de 40 s para toda la SEC (`SEC_PLAZO`): el máximo es ~70 s. Las empresas sin consultar quedan como falla y salen en el aviso. Prueba: `test_sec_lenta_respeta_el_plazo`.

## Preguntas
1. ¿El plazo de 40 s deja algún camino en que una empresa no consultada pase como «sin reportes» sin aviso?
2. ¿Queda algo que impida fusionar?
