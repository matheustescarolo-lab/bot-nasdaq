# Pre-registro · Delta real de órdenes del NQ (9-dic-2026)

Congelado **antes** de ver cualquier dato. Si algo cambia después de ver resultados, se reporta y ese resultado pierde validez.

- **Hipótesis:** una ruptura respaldada por compra (o venta) agresiva real sigue; una sin respaldo falla.
- **Datos:** Databento, CME Globex, `NQ.v.0` (contrato con más volumen), esquema `trades` (lado agresor), 9:30–16:00 NY. Solo se guarda la agregación de 5 min (compra, venta, volumen, último precio) en la caché privada de Actions. Los datos crudos no se suben al repo público.
- **Rasgo F:** (compra agresiva − venta agresiva) / volumen, acumulado desde las 9:30, por la dirección del trade.
  - ORB: hasta la vela anterior a la ruptura.
  - Ruido: hasta la vela de entrada, porque entra a su cierre.
- **Base:** reglas del bot (BE $150, sacudida 0.6%, sin ORB en Fed, escalera, stop 1%, filtro de caída), sin las demás capas. Costos $3 (ORB) y $4 (ruido) por MNQ.
- **Variantes (solo estas 4):**
  - ORB V1: no tomar el trade si F < 0.
  - ORB V2: mitad de tamaño si F < 0.
  - Ruido V1 y V2: lo mismo.
- **Se acepta una variante solo si cumple todo:**
  1. Control de datos con correlación ≥ 0.8.
  2. t de la diferencia diaria ≥ 2.5 en 2019–26. Es más exigente que 2.0 porque son 4 pruebas.
  3. Mejora en 2019–22 **y** en 2023–26.
  4. No empeora 2011–18, si se bajó ese periodo.
- **Si se acepta:** se lleva a Neon. El cambio al bot solo entra con el «sí» de Matheus. Además, el bot necesitaría el delta en vivo, algo que hoy no tiene: sería un proyecto aparte, con su propio costo.
