# Guía para revisores automáticos

Bot de trading para una cuenta FTMO. Responde en español. No edites código: solo revisa.
Antes de revisar, lee `auditoria/AUDITOR.md` (qué mirar) y `auditoria/HANDOFF.md` (qué dice el autor que hizo).

## Code Review Rules
- **Dinero y reglas de FTMO:** trata como P1 (o P0 si puede perder la cuenta) cualquier fallo que rompa un límite de pérdida, duplique u olvide una posición, o arriesgue más de lo indicado.
- **Validez de los estudios:** trata como P1 todo error de datos, costos o estadística que cambie una conclusión. Revisa también las tablas de los archivos `.md`, no solo el código.
- **Coherencia:** trata como P1 toda afirmación de `auditoria/HANDOFF.md` que no coincida con el código o con los resultados.
- Reporta todos los hallazgos, con archivo, línea y por qué importa. Si algo no se puede verificar, dilo.
