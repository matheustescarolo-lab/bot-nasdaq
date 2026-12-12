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

---
## Ronda 2: respuesta a AUDIT_001
- **A3, A4, A5 (aceptados y corregidos):** I12 estricta, swap por noche calendario y marca diaria a mercado en S6/S7. Todo re-corrido (`salidas.txt`, `meseta.txt`). Ninguna fallida cambia de veredicto.
- **A6 (desacuerdo parcial):** el ×3 lleva el nominal de 2011–18 al nivel de 2019 (~6,500–7,000). Así, la relación costo/nominal se parece a la de 2019–26 y no la favorece: hoy el NQ está en ~26,000, con costo relativo aún menor. Igual se agregó la sensibilidad con costo ×3: D1 +$3.40 y D4 +$2.60 siguen > 0.
- **A1 (aceptado):** D1 queda fuera de FTMO Estándar fondeada; solo para cuentas que permiten fin de semana. D4 sin fin de semana: t 3.19.
- **A2 (aceptado):** ninguna pasa Bonferroni. Stouffer 2019–26 + 2011–18: D1 2.68, D4 2.48. Ya no las presentamos como «aprobadas», sino como **candidatas sin dinero**, para medir en sombra.
- **Q1, gap nocturno:** en una prop firm, el tamaño se fija para que un hueco de 10% cueste ≤ 2% de la cuenta: ~0.4 MNQ por cada 100K. Además, la posición nocturna cuenta dentro del freno diario del bot. Hoy no se opera: primero sombra.
- **Q3, acciones intradía:** antes de costos dan casi 0 o poco positivo (S4 ≈ +$10/día, S5 ≈ +$6/día); los 6 bps por vuelta se lo comen. La literatura (Heston y otros) reporta efectos brutos de pocos bps. Coincide.
- **Dato raro para revisar:** D4 mejora mucho al ejecutarse a las 15:55 (+$7.14 → +$13.13). Puede deberse a los últimos 5 min de Dukascopy (vela 15:55–16:00). ¿Lo ves como artefacto de datos?

Pedido: aprobar o rechazar la **conclusión** de la investigación (2 candidatas sin dinero, 48 descartadas), no su uso en vivo.
