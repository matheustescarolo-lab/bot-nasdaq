# Monitoreo semanal del bot en vivo

Generado automáticamente cada sábado · reto FTMO desde 2026-12-02 · reglas en `PREREGISTRO.md` · este informe no cambia nada del bot.

## Estado: VERDE: dentro de lo esperado

| Dato | Valor |
|---|---|
| Días con resumen | 17 (operó en 14) |
| Resultado acumulado | $+5,017.52 · equity $105,017.52 · cuadra con la equity |
| Promedio por MNQ base | $+49.19/día (esperado: realista $23.4, mitad $18.38) |
| Rango del 95% con 17 días | ±$164: con tan pocos días no se puede distinguir ventaja de suerte |
| Días ganadores / perdedores | 6 / 8 (histórico: 41% ganadores, ganancia media +$322, pérdida media −$156 por MNQ base) |
| CUSUM | 65 de 8,500 (alarma si lo pasa) |
| Peor día por MNQ base | $-333 (límite histórico -1,367) |

## Ejecución

- Entradas: 27 · a mercado (sin orden pendiente): 1.
- Deslizamiento medio: +0.94 pts (≈ $+1.89 por MNQ; la simulación base descuenta $3 por MNQ por operación en el rango de 30 min y $4 en el ruido, en total; por eso los escenarios «realista» y «mitad» suman $14 y $19.5 más por contrato por día).
- Zona de ruido contra el cierre de la vela: +4.42 pts de media en 14 entradas (t 1.7) → sin acción. Se revisa a las 15 y se decide a las 30.
- Reconexiones de MT5: 2 · errores: 2 · días con contexto incompleto: 14.

## Qué hacer según el estado

- VERDE: nada.
- AMARILLO: revisar con Claude y Neon qué pasó. No se cambia nada sin el «sí» de Matheus.
- ROJO: pausar la cuenta propia y no comprar retos nuevos hasta revisar. En FTMO la pérdida máxima ya está acotada al costo del reto.

Importante: la alarma estadística es lenta a propósito (máx. 5% de falsas alarmas al año). La protección principal es el presupuesto máximo de pérdida y los límites de FTMO.
