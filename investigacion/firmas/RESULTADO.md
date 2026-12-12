# ¿Qué prop firm suma al plan E? (12-dic-2026)

Simulador: `investigacion/escala/portafolio9.py` (portafolio8 aprobado + escalado aprobado) con reglas por firma: capital (`cap`), límites por fase (`dd_d1`/`maxdd1`), drawdown máximo (`maxdd`), tope de ganancia diaria (`cap_dia`), una sola fase (`una_fase`), cobro parcial (`frac_pago`/`min_pago`). Plan E de base: 4 FTMO desde el inicio, reserva de $10k, escalado; las demás firmas entran con las ganancias (después del 1er cobro, como en el plan aprobado). 1,500 rutas bootstrap, 3 años. Las reglas vienen de `claude/propfirms-bots-dic2026.md`; lo no publicado se supuso prudente. Todas las cuentas corren el mismo bot (mismo camino cada día = correlación 1.0).

| Se agrega a la base | 3 años, mediana: realista (dif.) | Mitad de ventaja (dif.) | Pierde en 3 años (real / mitad) | ≥$50k en 2027 (real) |
|---|---|---|---|---|
| Base (plan E, solo FTMO) | $181.6k | $112.0k | 20% / 31% | 40% |
| CTI 2-Step | $214.6k (+$33.0k) | $120.2k (+$8.2k) | 21% / 32% | 39% |
| The5ers High Stakes | $208.5k (+$26.9k) | $121.3k (+$9.3k) | 21% / 31% | 40% |
| Audacity Ability Challenge | $206.2k (+$24.6k) | $120.6k (+$8.6k) | 20% / 31% | 40% |
| Blueberry Prime | $197.5k (+$16.0k) | $113.9k (+$1.9k) | 21% / 32% | 40% |
| E8 Pro | $192.3k (+$10.7k) | $114.6k (+$2.6k) | 21% / 31% | 40% |
| FundedNext 25K (EA + VPS) | $187.9k (+$6.4k) | $115.0k (+$3.0k) | 20% / 31% | 40% |
| LucidFlex 50K ×5 (reto 3 MNQ, fondeada 1) | $183.1k (+$1.5k) | $103.8k (−$8.2k) | 22% / 33% | 39% |
| LucidFlex 100K ×5 (reto 4, fondeada 2) | $166.1k (−$15.5k) | $90.4k (−$21.6k) | 25% / 34% | 38% |
| **Top 3 (Audacity + The5ers + CTI)** | **$256.7k (+$75.1k)** | **$138.6k (+$26.6k)** | 22% / 33% | 40% |
| Las 6 firmas CFD | $281.3k (+$99.7k) | $138.2k (+$26.2k) | 23% / 34% | 40% |
| Top 3 con Audacity comprada desde enero | $267.9k | $135.1k | 24% / 34% | **45%** (mitad 35%) |

Lectura:
- Suman de verdad CTI, The5ers y Audacity (positivas también con mitad de ventaja). Blueberry, E8 y FundedNext suman poco y casi nada con mitad de ventaja; agregarlas sube la probabilidad de perder y el bolsillo.
- Lucid resta: el drawdown que sube con el balance, el tope por cobro y el conector de futuros que haría falta no compensan.
- En 2027 casi no cambia nada porque las firmas nuevas entran después del 1er cobro. Para mover 2027, solo Audacity comprada en enero: 40% → 45% (mitad 31% → 35%), con un poco más de riesgo.
