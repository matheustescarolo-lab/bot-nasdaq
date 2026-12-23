# Ronda 18: un bot hecho para 2025–26. PRE-REGISTRO (23-dic-2026, antes de correr)

Pedido de Matheus: cambiar la estrategia para que sea muy buena en 2025 y 2026, y ver qué resultados da. No toca el bot en vivo.

## Pregunta
1. ¿Qué tan bueno puede ser un bot diseñado mirando 2025–26?
2. ¿Esa mejora es real, o sale de elegir la mejor de miles con suerte? Se contesta con días que la elección no vio.

## Espacio de búsqueda (mucho mayor que las 60 versiones de la ronda 16)
Velas de 5 min, todo cerrado a las 15:55 NY, 1 MNQ por pata, sin capas de tamaño. 20,000 versiones al azar de cada familia A y B, y todas las de C. La versión actual siempre está incluida.
- **A. Rango de apertura:** duración 5–90 min; ambas direcciones, solo compra, solo venta o en contra de la ruptura; stop en el otro lado, a la mitad o a un cuarto del rango; break even 0/75/150/300/600 $; objetivo ninguno/1/2/3 veces el riesgo; salida 12:00/14:00/15:55; última entrada 11:30/13:00/15:50; con o sin sacudida; filtros (ninguno, sin días tras caída > 1%, a favor del día anterior, a favor del hueco).
- **B. Zona de ruido:** ancho 0.5–1.6; chequeo cada 5–60 min; memoria 5–60 días; ambas, compra, venta o en contra; con o sin VWAP; escalera 0/100/200/400 $; stop 0.5%/1%/ninguno; inicio 10:00/11:00/12:00; última entrada 14:00/15:30; los mismos filtros.
- **C. Impulso o reversión a una hora:** a la hora T1 se sigue (o se va en contra) del movimiento desde la apertura hasta T2, con umbral 0/0.5/1 veces lo normal y los mismos filtros.

**Costos:** $10 por operación en A, $11 en B y C (los del backtest más ~$7 por operación, equivalente al escenario realista).

## Recetas para adaptar (se elige solo con los días de entrenamiento)
- **R1, la mejor:** la pareja A+B de mayor Sharpe entre las 50 mejores de cada familia; se suma la mejor C si sube el Sharpe.
- **R2, el promedio de las mejores:** promedio de las 100 mejores de A más el promedio de las 100 mejores de B.
Comparación: el bot actual (A y B actuales) con los mismos costos.

## Pruebas
1. **Con trampa:** elegir y medir en 2025–26. Es lo pedido; se informa, pero no aprueba.
2. **¿Cuánto es suerte?** Se quita la media a cada versión (ventaja cero), se remuestrea en bloques de 10 días y se repite la elección R1 1,000 veces. Sale el Sharpe que da la pura suerte.
3. **Dentro de 2025–26, sin trampa:** cuatro bloques seguidos de ~117 días. Se elige con tres y se opera el cuarto.
4. **La misma receta en otros años:** cada semestre de 2021 a 2026 se elige con los 24 meses anteriores y se opera el siguiente.
5. **Examen final:** 18-nov a 18-dic-2026, velas de Tickmill, con lo elegido en 2025 → 17-nov-2026. Son ~22 días: solo descarta desastres.

## Criterio para proponer un cambio (los cuatro)
- Prueba 3: más $ por día y más Sharpe que el bot actual, mejor en al menos 3 de 4 bloques y diferencia con t ≥ 1.5.
- Prueba 4: diferencia > 0.
- Prueba 1 por encima del 95% de la suerte (prueba 2).
- Prueba 5: diferencia > 0.

Si pasa: simulador FTMO, Neon y «sí» de Matheus. Si pasa la 3 pero falla otra: a papel. Si falla la 3: no se cambia.

## Detalles fijados antes de ver resultados (23-dic)
- Una versión solo compite si opera en al menos 25% de los días de entrenamiento.
- Cada receta se escala para tener en el entrenamiento la misma desviación diaria que el bot actual: se compara con el mismo riesgo.
- El buscador en C da lo mismo que el motor del proyecto con la versión actual: 0 diferencias en 1,904 días.
