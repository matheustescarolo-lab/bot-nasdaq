# Paso 3: ablación (quitar una pieza a la vez). PRE-REGISTRO (12-dic-2026, antes de correr)

Pedido por la due diligence (punto «Ablation / sensibilidad»), autorizado por Matheus.

**Bot de referencia:** el que corre en vivo = reglas completas + capas activas (volatilidad, gigantes ×1.5, filtro de caída, tope 2×). Las 4 capas en sombra (COT, VIX9D, NFP, cierre de ayer) ya están apagadas.

**Piezas que se quitan, una a la vez:**
- Reglas: break even del ORB (+$150); sacudida del ORB (0.6%); sin ORB en día de Fed; escalera de la zona de ruido.
- Capas de tamaño: tamaño por volatilidad; gigantes ×1.5; filtro de caída; tope 2×.
- Las protecciones (stop de 1% del ruido, freno diario, cierre 15:55) NO se ablan: son de seguridad.

**Medida:** diferencia diaria pareada (bot completo − bot sin la pieza), en $/día por MNQ base (base 6, redondeo como el bot). Se mide en:
- 2019–22 (1.ª mitad);
- 2023–26 (2.ª mitad);
- 2011–18 (NSX ×3), donde la pieza existe. Gigantes no tiene datos antes de 2019.

**Criterio, por pieza:**
- **Aporta:** diferencia > 0 en todos los periodos disponibles Y Stouffer de las t de esos periodos ≥ 1.5.
- **Dudosa:** diferencia > 0 en todos los periodos pero Stouffer < 1.5, o falta un periodo.
- **No aporta:** diferencia ≤ 0 en algún periodo.

Solo las «no aporta» pasan a la prueba del simulador FTMO (12 meses, realista y mitad). Allí se compara mediana, «pierde» y medianas por mitad.

**Ningún cambio al bot en vivo** sale de aquí. Una propuesta para apagar algo se haría después de la fase 1, con Neon y el «sí» de Matheus.
