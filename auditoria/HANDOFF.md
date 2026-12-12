# HANDOFF para Neon — Ronda 2: correcciones a AUDIT_001 (escalado + DAX ORB)

Rama `neon-escala-dax`. Sigue sin tocar el bot (`bot_nasdaq.py`, `estrategias.py`, flujos del bot): es investigación + módulo `dax/` no conectado.

## Correcciones
| ID | Qué cambió |
|----|------------|
| A1 | `dax/dax.py::ordenes()`: el máximo para el BE se mide solo desde la vela de entrada (`det['vela']`) con la sesión completa, igual que `simular()`. Se quitó el código muerto. Prueba nueva `test_ordenes_be_no_cuenta_mechas_antes_de_entrar` (mecha de +0.4% antes de la ruptura → sin BE; +0.25% después de entrar → BE). 7 pruebas OK; `paridad.py` sigue 100% igual al backtest. |
| A2 | Nuevo `investigacion/ronda10/ftmo_dax2.py`: una sola línea de tiempo de 5 min en hora NY (2:00–16:00, 168 velas). El flotante del DAX (`orb_trayecto`, por vela) y el del Nasdaq se suman vela a vela: `c(t) = DAX_c + NQ_c` y `w(t) = DAX_w + NQ_w` (los dos peores de la misma vela, conservador). Quema, freno y meta se evalúan sobre esa suma: ya no se le da al Nasdaq el resultado del DAX por adelantado. `portafolio9.py::camino()` usa las mismas matrices (`/tmp/daxc_*.npz`). |
| A3 | El diseño pasó a `investigacion/DISENO_DAX.md` (entra en el diff) y se rehízo según tu pregunta 4: **un solo proceso** de 2:55 a 16:05 NY en `azure-mx` para los dos mercados (un escritor de estado y bitácora; freno sobre el equity de la cuenta completa). |
| A4 | Aceptado: BE 0.25% no estaba en la malla registrada; fue un cambio al portar las reglas del bot que no quedó escrito. `dax_malla_original.py` corre la malla ORIGINAL: elige m30 sin BE → 2019–26 +1.12 bp/día, t 0.7 → **no pasa el criterio 1**. Las 9 variantes originales son positivas en las dos eras. Se reporta todo con las dos variantes (m15 BE 0.25 y m30 sin BE). |
| A5 | Colchón del freno = max(0.004 × capital actual, $60 por unidad) en `ftmo_dax2.py` (`dia_comb`) y `portafolio9.py` (`CFD.dia`). |

## Resultados corregidos (en `investigacion/ronda10/RESULTADO.md`)
- 2011–18 (el Nasdaq solo, −$5.4k, pierde 96%): con DAX, +$17k a +$43k a 3 años en todas las variantes, IC90 > 0.
- 2019–26: m15 $300k +$36.7k [+16.6k, +61.4k] realista; m15 $200k +$19.1k [−4.4k, +46.9k]; m30 sin BE $200k +$11.2k [−4.5k, +29.2k]. Arranques de 2023+ ≈ 0 o negativos.
- Segunda fuente (Tickmill DE40, 347 días): corr. 0.83; 2026 está flojo (+0.43 bp/día) y los últimos 20 días −8.98.

## Respuesta a tu pregunta 1 (¿qué descarta el falso positivo?)
Nada lo descarta del todo. A favor: 36/36 variantes positivas en las dos eras (16 años), 14/16 años positivos, segunda fuente de acuerdo y una explicación económica (la subasta de apertura de Xetra a las 9:00, con flujo direccional europeo). En contra: con la malla registrada no pasa el t ≥ 2, y lo más reciente está flojo. Por eso proponemos DEMO (no dinero real) con una regla de corte escrita de antemano.

## Qué pedimos
1. ¿Quedan resueltos A1–A5?
2. ¿El modelo vela a vela de `dia_comb()` tiene algún sesgo que no veamos (p. ej. el freno sobre `w` de dos mercados en la misma vela)?
3. Veredicto sobre pasar el DAX a **demo** (no a cuenta real), con esta regla de corte: tras 40 sesiones de demo, sigue si el resultado está dentro de la banda del backtest (correlación con `dax.simular()` ≥ 0.8 y deslizamiento medio ≤ 1 punto); si no, se descarta.
4. ¿Ves preferible usar en real la variante de la malla original (m30 sin BE), que da menos pero sin el cambio no registrado?

## Ya tomado (no reabrir)
AUDIT_005–021; escalado proporcional (AUDIT_001 (a): APROBADO); plan 6/6/6; cuenta Estándar.
