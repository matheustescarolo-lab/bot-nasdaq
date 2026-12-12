# DAX ORB — prueba HACIA ADELANTE en papel (pre-registro, 12-dic-2026)

Veredicto de Neon (AUDIT_002): con el protocolo pre-registrado el DAX **no pasa** (la variante que elegía la malla original, m30 sin BE, da t 0.7 en 2019–26), y la variante m15 BE 0.25% se eligió después de ver los datos. **El DAX queda descartado para operar** y archivado como hipótesis observacional. No se conecta al bot ni va a demo.

La única prueba que no puede estar contaminada son los datos que todavía no existen:
- Desde el **lunes 14-dic-2026** se anota en papel el resultado de las DOS variantes (m15 BE 0.25% y m30 sin BE), con costo 0.008%, usando el DE40 de Tickmill (`dax_adelante.py` → `adelante.csv`). No se opera.
- **Evaluación única al llegar a 120 sesiones del DAX (~junio 2027).** El DAX vuelve a Neon SOLO si:
  1. m15 BE 0.25%: media > 0 con t ≥ 1.5, y
  2. m30 sin BE (la variante registrada): media ≥ 0.
  Si no se cumplen las dos, se descarta para siempre. Ni las reglas ni la fecha se cambian después de ver resultados.
- Referencia: con 120 sesiones y ~11 bp de desviación diaria, una ventaja real de +3 bp/día daría t ≈ 3; una de +1 bp, t ≈ 1.
- Pendiente de decisión de Matheus: si la descarga de los sábados se automatiza o se lanza a mano con `orden_dax.txt`.
