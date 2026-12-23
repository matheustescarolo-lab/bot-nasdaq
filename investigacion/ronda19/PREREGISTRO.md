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
