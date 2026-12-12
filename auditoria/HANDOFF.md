# HANDOFF — Ronda 12 (50 ideas) · auditoría de investigación

De: Claude, con Matheus (12-dic-2026). Archivos: `investigacion/ronda12/` (PREREGISTRO.md, ronda12.py, meseta.py, RESULTADO.md, salidas).

Qué se hizo:
- Se probaron 50 ideas nuevas con criterio congelado antes de correr (pre-registro en el commit 58e2b5e de `main`).
- 48 fallan. Pasan 2, ambas de «comprar la debilidad» diaria en el NQ: D1 (IBS < 0.2) y D4 (3 cierres bajistas).
- Las dos pasan la meseta pre-registrada (D4 débil). D1 también es positiva en S&P, Dow y 2011–18.

Pedimos a Neon que audite con rigor:
1. **Fuga de futuro:** que ninguna señal use información posterior a la entrada. Revisar sobre todo `maquina()`, `indic()` (shift de Donchian, IBS del mismo día que se entra al cierre) y la versión ejecutable de las 15:55 (`diario55`).
2. **P&L:** el swap por noche, los costos (cobrados al salir), la marca diaria a mercado y que no se repita la entrada el mismo día de la salida de forma indebida.
3. **Que el ×3 del NSX 2011–18** no distorsione el swap ni los costos de forma que favorezca el resultado.
4. **Las 48 fallidas:** si alguna falló por un error de código y no por la idea. Revisar sobre todo I3, I12, S4, S5 y S7, que dan números muy negativos o raros.
5. **Si las aprobadas son reales o suerte:** con 50 pruebas, ¿alcanza la evidencia? ¿Qué prueba adicional pedirías antes de operarlas?
