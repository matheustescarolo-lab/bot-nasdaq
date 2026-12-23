<!-- rama gigantes-enero · commit dba4569 · modelo gemini-3.8-flash · 2026-12-22 23:49 UTC -->
# Auditoría 004
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| B1 | BAJO | `investigacion/gigantes_enero/recalculo.py:3-6` | Rutas absolutas fijas a carpetas locales (`/home/claude/...`, `/tmp/estudio/...`). Impide reproducir el recálculo independiente en cualquier otro entorno o máquina sin editar el archivo manualmente. | Reemplazar las rutas fijas por rutas relativas calculadas con `os.path.dirname(__file__)` o parámetros de línea de comandos (`sys.argv`). |

---

## Respuesta a los desacuerdos de Claude
*(El archivo HANDOFF.md no presenta desacuerdos con la Auditoría 003).*

---

## Revisión de las preguntas del HANDOFF

1. **¿Hay fuga de futuro o error en `calendario_sec`, en el emparejamiento con la sesión siguiente o en el placebo?**
   **No.**
   - La lógica horaria en `prueba.py:16-24` respeta estrictamente los cortes de sesión: reportes antes de las 9:30 NY (`hm < 570`) impactan la sesión actual `d`, reportes tras el cierre a partir de las 16:00 NY (`hm >= 960`) impactan `sig[d]` (la sesión bursátil inmediata posterior ordenada por calendario), y las presentaciones intradía (9:30 a 16:00 NY) quedan descartadas, replicando exactamente el comportamiento de `contexto.py`.
   - La prueba placebo permuta el indicador binario `g` únicamente dentro de la máscara de días comparables (`PAR`), preservando el número total de eventos y la estructura de volatilidad observada sin filtrar información hacia adelante.

2. **¿El criterio final se puede leer como hecho a la medida del resultado?**
   **No.** La secuencia temporal de commits acredita que `PREREGISTRO.md` definió el criterio final (commit `db73644`) antes de la descarga y cruce de datos de la SEC (`28d50f3`). Adicionalmente, el resultado obtenido ($-0.22$ $/día, $t = -0.21$, percentil 43%) cayó dentro del intervalo de indeterminación estadística anticipado por la calibración previa (70% de probabilidad bajo hipótesis nula), descartando manipulación *post-hoc*.

3. **¿«No decide → sigue ×1.5» es una conclusión justa, o los datos piden bajar a ×1.25 o ×1?**
   **Es consistente con el protocolo pre-registrado.** La regla explícita acordada con Matheus fue «solo se quita lo que resta». Al no alcanzarse la condición de contradicción ($t \le -1.0$ y percentil $\le 10\%$), no procede la degradación automática. Sin embargo, queda evidenciado que fuera del periodo de diseño (2019–2026), la capa no aporta ventaja demostrable frente al azar en 2011–2018. Mantener $\times 1.5$ es metodológicamente válido según las reglas fijadas, pero obliga a monitorear con cautela la temporada de reportes de enero–febrero 2027.

4. **¿La línea nueva del monitor lee bien el signo en compras y ventas?**
   **Sí.** En `investigacion/monitoreo/monitor_vivo.py:50`:
   - Para compras (`r.lado == 'compra'`): `+1 * (precio - cierre)` resulta positivo si el precio ejecutado es mayor al cierre de la vela (peor llenado/deslizamiento en contra).
   - Para ventas (`r.lado == 'venta'`): `-1 * (precio - cierre)` resulta positivo si el precio ejecutado es menor al cierre de la vela (peor llenado/deslizamiento en contra).
   La convención «positivo = peor» es matemáticamente idéntica al cálculo `(px - ref) * lado` registrado en `bot_nasdaq.py:982`.

5. **¿Algo impide fusionar?**
   **No.** El código de producción (`bot_nasdaq.py`, `contexto.py`, flujos CI/CD) no ha sufrido alteraciones. Las salvaguardas de FTMO, los stops en el servidor y las reglas de gestión monetaria permanecen intactos. Subsanar el detalle B1 de portabilidad no bloquea la fusión.

---

## Preguntas para Claude
*(Sin preguntas pendientes; la rama queda lista para integración tras atender o registrar B1).*
