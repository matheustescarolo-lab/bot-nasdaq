# Ronda 19: un bot que reconoce el contexto y se adapta. PRE-REGISTRO (23-dic-2026, antes de correr)

Idea de Matheus: leer con qué época se parece el mercado de hoy y cambiar el comportamiento del bot según ese contexto, actualizándolo siempre. No toca el bot en vivo.

## Datos
Velas de 5 min del Nasdaq, 2011–2026 (NSX y Dukascopy), llevadas a un precio constante de 25,000 para comparar épocas (el break even y la escalera quedan en % del precio). Costos $10 (rango) y $11 (ruido) por operación. Sin capas de tamaño.

## Contexto (todo conocido antes de abrir)
Rango medio de 14 días en %; ese rango contra su mediana de un año; rendimiento de 20 días; distancia a la media de 200 días; «limpieza» de los últimos 20 días (avance neto / rango del día); tamaño medio del hueco de apertura en 20 días; rendimiento de ayer. Se normaliza solo con el pasado.

## Tres formas de leer el mercado
- **M1, parecidos:** cada día se buscan los 250 días pasados más parecidos («¿a qué época se parece hoy?»).
- **M2, regímenes:** 4 tipos de mercado (k-medias), recalculados cada mes con el pasado.
- **M3, racha:** lo que mejor funcionó en los últimos 60 días.

## Dos formas de actuar
- **D1, encender, apagar y agrandar** cada estrategia: ×0 si perdió en ese contexto (t < 0), ×1 si 0 ≤ t < 1, ×1.5 si t ≥ 1.
- **D2, cambiar de reglas:** en ese contexto se usa la mejor de 7 variantes de cada estrategia.
  - Rango: actual, 15 min, 60 min, solo compra, solo venta, objetivo 2R, salida 14:00.
  - Ruido: actual, ancho 0.7, ancho 1.3, solo compra, solo venta, chequeo cada 15 min, chequeo cada 60 min.

Son 6 bots adaptables. Se operan desde 2013 (dos años para aprender), siempre con datos anteriores, y se comparan con el bot fijo **a igual riesgo** (misma desviación en ventana de un año anterior).

## Criterio
Un bot adaptable sirve si, contra el fijo: gana más por día a igual riesgo en 2013–18, 2019–22 y 2023–26; t ≥ 2.4 en total (corrige por 6 intentos); no es peor en 2025–26; y supera al 95% de 500 calendarios de contexto desplazados al azar (placebo: mismas decisiones, contexto equivocado).
Si solo le falta la t: a papel. Si falla los periodos: no se usa.

## Informativo
- **Techo:** cuánto ganaría un bot que supiera de antemano la mejor variante de cada año.
- A qué años se parece el mercado de los últimos 20 días.

# Segunda parte: ¿la receta sirve en mercados que nunca vio? (escrito después de ver el Nasdaq y antes de correr esto)
Resultado en el Nasdaq: solo M1-D1 (parecidos + encender/apagar/agrandar) mejora en todos los periodos (+$3.7/día, t 1.0, supera al 96% del contexto equivocado). Le falta la t. Es 1 de 6, así que pudo ser suerte.

**Prueba:** la misma receta congelada (250 parecidos, mismos 7 datos, mismos umbrales), sin ajustar nada, en S&P 500, DAX, CAC, FTSE y Nikkei, 2011 → 13-nov-2026. Mismas dos estrategias en las primeras 6.5 horas desde la apertura local, precio constante de 25,000, mismos costos. Sin volumen real: VWAP simple. Sin rango en días de la Fed solo en el S&P. DAX sin el tramo contaminado (15-jun-2020 a 3-dic-2023).

**Medida:** para cada mercado, z = (diferencia real − media de 500 contextos desplazados) / desviación de esos 500. Así no cuenta como mérito apagar una estrategia que allí nunca gana.

**Criterio:** se confirma si z > 0 en al menos 4 de 5 y el Stouffer de los cinco es ≥ 1.64. Si no, el contexto queda solo como observación.
