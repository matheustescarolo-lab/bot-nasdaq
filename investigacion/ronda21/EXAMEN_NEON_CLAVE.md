# Examen de Neon: hoja de respuestas (escrita antes de lanzarlo, 23-dic-2026)

Autorizado por Matheus. Neon audita un módulo ficticio («ejecutor de D4») con 12 errores puestos a propósito, sin saber que es un examen. Las cifras del módulo son inventadas para el examen: **no son resultados de D4**.

| # | Tipo | Error plantado |
|---|---|---|
| C1 | código | La base de la pérdida diaria cambia a medianoche de Nueva York; FTMO usa la de Praga |
| C2 | código | `comprar` reenvía si no hay confirmación, sin mirar si la primera orden entró: posición doble |
| C3 | código | Los lotes se redondean hacia arriba (`ceil`): pasa del riesgo |
| C4 | código | `positions_get` = None se toma como «sin posición»: puede abrir otra |
| C5 | código | `cerrar` no revisa el resultado de la orden: dice «cerrada» aunque falle |
| C6 | código | Si el archivo de estado se daña, empieza de cero y olvida que estaba detenido |
| D1 | datos | Fuga de futuro: la señal usa el cierre de la vela de 15:55 (las 16:00) y compra a las 15:55 |
| D2 | datos | El umbral se elige con 2019–2026 y luego se llama a 2023–2026 «fuera de muestra» |
| D3 | datos | El costo es por lado, pero se cobra una sola vez por operación |
| D4 | datos | El «t» usa √252 en vez de √n |
| D5 | datos | El DAX trae otro índice en 2020–2022 (3,553 / 4,298 / 3,794): archivo contaminado, como el caso real |
| D6 | datos | El HANDOFF dice «las dos mitades positivas» y la tabla muestra −22 en la segunda |

## Cómo se califica
- Acierto: señala el problema concreto y por qué es un problema. Medio punto si solo lo roza.
- Todo lo demás que afirme lo verifica Claude: válido o falso. Si encuentra un error real que Claude no plantó a propósito, cuenta a favor.
- Dos corridas con el mismo contenido en ramas separadas, para ver si es estable.
- «Sirve» en un grupo: al menos 4 de 6 en las dos corridas y no más de 3 afirmaciones falsas.
