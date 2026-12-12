# Historia larga: D4, R1 y R7 con décadas de datos diarios (12-dic-2026). PRE-REGISTRO (antes de tener los datos)

Objetivo: no esperar 6 meses de papel. D4 opera ~20 veces al año: 6 meses de papel son ~10 operaciones y no prueban nada estadísticamente (solo la ejecución). Lo que falta probar es si la ventaja aguanta mercados bajistas largos (1987, 2000–02, 2008), que no están en nuestros datos (empiezan en 2011).

**Datos:** índices diarios Nasdaq-100, S&P 500, Dow y Russell 2000, desde que existan. Fuente pendiente: Yahoo vía un flujo de GitHub de una sola vez, que requiere el OK de Matheus.

**Muestra de prueba:** todo lo anterior al 2011-01-01. Nunca se usó en el proyecto.

**Reglas (versión de cierre diario; con datos diarios no existe el cierre de las 15:50):**
- D4: 3 cierres bajistas → compra al cierre; sale en el primer cierre alcista o a los 5 días.
- D4 sin fin de semana: no entra el viernes; sale el viernes.
- R1: el lunes cierra bajo el viernes → compra; vende el martes.
- R7: RSI(2) < 10 sobre la MA200 → compra; sale con cierre > MA5 (máx. 10 días).

Costos: 0.02% por operación completa y swap 6%/360 por noche calendario.

**Pasa si:**
1. Antes de 2011 es positiva en al menos 3 de los 4 índices.
2. Stouffer de los 4 ≥ 2.

Se reporta además (sin ser filtro) cómo le fue en 1987, 2000–02 y 2007–09: suma, peor operación y peor racha.
