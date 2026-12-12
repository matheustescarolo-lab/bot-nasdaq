# Ronda 11: resultados (12-dic-2026). Pre-registro: PREREGISTRO.md (commit beab116). Salida completa: salidas.txt

**Veredicto: ❌ las tres pistas fallan.** Van ~48 ideas descartadas.

- **H1 tamaño por volatilidad:** el Sharpe casi no cambia en 2019–26 (+0.01; IC90 [−0.14, +0.18]) y baja en 2011–18 (−0.13; con los vecinos −0.11 a −0.29).
  - Sí reduce la peor racha de 20 días en 2019–26 (−$4,006 → −$2,575), pero en 2011–18 la empeora (−$2,927 → −$3,115).
  - No pasa. La literatura ya lo advertía: el tamaño por volatilidad baja la dispersión pero no sube el rendimiento.
- **H2 área de valor (TPO):** el rechazo hacia el POC deja ~$0 antes de costos (+$0.8 por trade) y es negativo en 2011–18. La regla del 80% también queda en ~0.
  - Coincide con lo que reporta un análisis público de TradingView (2019–26): en el NQ, apostar contra los bordes del área de valor no funcionó.
  - No se reproduce el paper de Alqaydi.
- **H3 signo de ayer × noche:** la peor celda elegida en la 1.ª mitad empeora fuera de muestra (ORB t −0.83 combinada; ruido −2.29).
  - **Dato bueno:** hasta la «peor» celda gana dinero (+$8.7/día ORB, +$9.6/día ruido). La ventaja del bot no depende de la dirección de ayer ni de la noche.

**Validación externa del bot:** Chuk (SSRN 7609644, oct-2026) replicó por su cuenta la banda de ruido de Zarattini en el NQ con datos de 1 min, 2020–jul 2026.
- Resultado: +$10.26 por día neto con 1 micro, Sharpe 1.14, positiva los 7 años.
- Fue una de solo 2 sobrevivientes entre 144 pruebas pre-registradas.
- Es el mismo componente «ruido» del bot, medido por otra persona con otros datos.
