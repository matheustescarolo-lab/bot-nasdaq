# HANDOFF para Neon: ronda 22, plan de US$10,000 con capital protegido (investigación; no cambia el bot)

Pedido de Matheus: con US$10,000, bajar a 5–10% la probabilidad de que el plan no funcione, comparado con dejar el dinero en un banco de Brasil al 13%.

## Archivos
- `investigacion/ronda22/PREREGISTRO.md`: reglas escritas antes de correr.
- `investigacion/ronda22/RESULTADO.md`: resultado, ataques y límites.
- `malla.py` (búsqueda), `conf.py` (ataques), `det.py` (detalle por año), `indep.py` (segundo simulador desde cero). `p.c` es el simulador principal; no viaja en este mensaje.
- Los scripts tienen rutas locales a propósito.

## Tabla de control (13% bruto, 15% de impuesto al final)
1.13^5 = 1.8424; ganancia neta 0.8424 × 0.85 = 0.7161; factor 1.7161. 10,000 / 1.7161 = 5,827. En riesgo: 4,173.

## Preguntas
1. ¿La lógica del piso y del candado en `indep.py` hace lo que dice el pre-registro? ¿Mira el futuro en algún punto?
2. ¿Es justo contar como éxito quedar por encima del banco a los 5 años, si el candado asegura una parte?
3. Sin ventaja le gana al banco 74% de las veces. ¿Es creíble por el formato (cuota limitada, 80% de la ganancia) o hay un error?
4. ¿Qué riesgo importante falta?

## Agregado: ronda 23 (`investigacion/ronda23/`)
Mismo plan, pero después del candado crece con ganancias hasta 4 cuentas (6/6/3 con 5% de colchón). Meta: US$400,000 en 5 años.
Tabla de control: mejor escenario (R) 72% llega; promedio de los cuatro mercados 30%; sin ventaja 1%.
5. ¿`indep2.py` cambia bien de etapa al activarse el candado?
6. ¿Es honesto llamar «realista» al escenario R? ¿Qué número debería ver el inversionista?
