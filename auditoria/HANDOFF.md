# HANDOFF para Neon — Investigación 12-dic: escalado proporcional en FTMO y estrategia DAX ORB 15 min

Rama `neon-escala-dax`, armada desde el commit anterior a esta investigación para que el diff muestre TODO lo nuevo (en `main` ya están los mismos archivos, más las salidas de las corridas). **No toca el bot**: `bot_nasdaq.py`, `estrategias.py` y los flujos del bot no cambian. El módulo `dax/` no está conectado a nada.

## Qué se pide auditar
### 1. Scaling Plan de FTMO con tamaño proporcional (6 MNQ por cada $100k) — `investigacion/escala/`
- `portafolio9.py` = `portafolio8.py` aprobado + Scaling Plan oficial (≥84 días hábiles, ≥10% del capital actual, ≥2 cobros, balance ≥0 → +25% del capital inicial y 90%; tope $2M) + `TAMF` (MNQ en fondeada) + `INI` (cuentas al inicio) + `DAXN` (DAX en las mismas cuentas).
- `verificar_fondeada.py`: secuencial derivado de `ftmo_plan_intradia.py` (AUDIT_017), con margen y límites escalados con el capital. Criterios pre-registrados en su encabezado.
- Resultado: 6 MNQ + escalado gana en realista (+$15.0k a 3 años, IC90 [+11.4k, +20.4k]), mitad (+$8.5k) y costos ×2 (+$3.1k). Bajar a 3 MNQ en la fondeada NO se certifica (pierde con mitad y costos ×2).
### 2. DAX ORB 15 min — `investigacion/ronda10/` y `dax/`
- `PREREGISTRO.md` (con enmiendas registradas y fechadas), `multimercado.py` (port en % de las reglas del bot, corr. 0.89 con el bot real en el Nasdaq), 15 mercados + 34 acciones: solo pasa el DAX ORB.
- `dax_robustez.py`: malla 36/36 positiva en 2011–18 y 2019–26; 14/16 años positivos; aguanta costos ×2 y sin sacudida.
- `dax_tickmill.py`: segunda fuente (Tickmill DE40, 347 días en común): corr. 0.83, medias +2.55 vs +2.91 bp/día; spread real 0.5–0.6 pts.
- `ftmo_dax.py`: DAX + Nasdaq en la misma cuenta (secuencial). Con $200–300k de nocional: 2011–18 pasa de −$5.4k a +$12.7k/+$25.7k; 2019–26 realista +$30.7k/+$41.3k. Contras: más quemas en la fondeada y arranques de 2023+ apenas negativos.
- `dax/dax.py` + `dax/test_dax.py` (6 pruebas) + `dax/paridad.py` (100% igual al backtest en 3,921 días) + `dax/DISENO.md` (integración propuesta).

## Preguntas
1. ¿Hay fuga de información o selección escondida en la ronda 10, además de la que ya se reconoce (1 pase entre ~30 pruebas)? ¿Las enmiendas al pre-registro se justifican?
2. En `ftmo_dax.py` y en `camino()` de `portafolio9.py`, el día combinado se aproxima con el peor punto del DAX y luego el camino del Nasdaq desplazado. ¿Es conservador o puede inflar el resultado? ¿Falta alguna regla de FTMO?
3. ¿El escalado de margen y límites en `dia2()` es correcto?
4. ¿Ves un riesgo operativo en el diseño de integración (`dax/DISENO.md`): dos corridas que se enciman (DAX 2:55–11:35 NY y Nasdaq 9:45–16:00) compartiendo el freno?
5. Veredicto por separado: (a) escalado proporcional; (b) DAX como estrategia candidata para pasar a demo.

## Ya tomado (no reabrir)
AUDIT_005–021; plan 6/6/6; cuenta Estándar; capas en sombra apagadas; 40 ideas descartadas (rondas 1–9).
