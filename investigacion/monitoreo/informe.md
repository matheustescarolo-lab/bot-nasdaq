# Monitoreo semanal del bot en vivo

Generado automáticamente cada sábado · reto FTMO desde 2026-12-02 · reglas en `PREREGISTRO.md` · este informe no cambia nada del bot.

## Estado: VERDE: dentro de lo esperado

| Dato | Valor |
|---|---|
| Días con resumen | 8 (operó en 6) |
| Resultado acumulado | $-698.08 · equity $99,301.92 · cuadra con la equity |
| Promedio por MNQ base | $-14.54/día (esperado: realista $23.4, mitad $18.38) |
| Rango del 95% con 8 días | ±$239: con tan pocos días no se puede distinguir ventaja de suerte |
| Días ganadores / perdedores | 2 / 4 (histórico: 41% ganadores, ganancia media +$322, pérdida media −$156 por MNQ base) |
| CUSUM | 190 de 8,500 (alarma si lo pasa) |
| Peor día por MNQ base | $-279 (límite histórico -1,367) |

## Ejecución

- Entradas: 11 · a mercado (sin orden pendiente): 0.
- Deslizamiento medio: +1.56 pts (≈ $+3.11 por MNQ; la simulación base descuenta $3 por MNQ por operación en el rango de 30 min y $4 en el ruido, en total; por eso los escenarios «realista» y «mitad» suman $14 y $19.5 más por contrato por día).
- Reconexiones de MT5: 1 · errores: 0 · días con contexto incompleto: 0.

## Qué hacer según el estado

- VERDE: nada.
- AMARILLO: revisar con Claude y Neon qué pasó. No se cambia nada sin el «sí» de Matheus.
- ROJO: pausar la cuenta propia y no comprar retos nuevos hasta revisar. En FTMO la pérdida máxima ya está acotada al costo del reto.

Importante: la alarma estadística es lenta a propósito (máx. 5% de falsas alarmas al año). La protección principal es el presupuesto máximo de pérdida y los límites de FTMO.
