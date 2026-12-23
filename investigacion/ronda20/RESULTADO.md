# Ronda 20: noticias y eventos. RESULTADO (23-dic-2026)

Pre-registro: commit 4727018 (subido antes de correr). Nada cambia en el bot.

**Veredicto: 0 de 12 pasan (|t| ≥ 2.9). Una queda en observación: T3.**

| # | Evento | Días | t | Veredicto |
|---|---|---|---|---|
| T1 | Hueco del Nasdaq ≥ 1%: bot | 354 | +1.07 | no |
| T2 | Hueco ≥ 1%: dirección | 354 | +0.47 (acierta 54%) | no |
| T3 | Nvidia ±5% ayer: bot | 190 | **−2.33** | observación |
| T4 | Nvidia con hueco ≥ 3%: bot | 148 | −0.26 | no |
| T5 | Polémica solo de Nvidia: bot | 32 | −1.04 | no |
| T6 | Nvidia con hueco ≥ 3%: dirección | 148 | −1.35 (acierta 49%) | no |
| T7 | 5+ acciones con hueco ≥ 3%: bot | 153 | −0.56 | no |
| T8 | CPI: dirección | 91 | −0.58 (46%) | no |
| T9 | NFP: dirección | 88 | +0.97 (58%) | no |
| T10 | Día después de la Fed: bot | 61 | −0.71 | no |
| T11 | 5 días tras Nvidia ±8%: bot | 159 | −0.78 | no |
| T12 | Ciclo de subidas de tasas: bot | 1,129 | +1.64 | no |

## T3 atacada (después de ver el resultado; exploratorio)
- Mismo signo en las dos mitades y en umbrales de 3% a 8%; placebo por corrimiento: percentil 0.4%.
- Con el filtro de caída que el bot ya tiene baja a t −1.67: evento −$10.5, resto +$42.0. Sin los días de reporte de Nvidia, t −2.17. Controlando el movimiento del Nasdaq (regresión), t −1.68.
- Fuera de la muestra (cuenta real): tras Nvidia ±5% el bot no operó el 7 y el 11-dic (filtro), perdió $1,672 el 8 y ganó $4,008 el 18-dic, su mejor día. Dos días operados: no prueba nada.
- Se mide en papel. No se toca el bot.

## Informativo
- El bot pierde en los días quietos (Nasdaq < 1%: 59% de los días, −$123 y −$71) y gana en los movidos (2–3%: +$444; > 3%: +$556, por MNQ base).
- En los días de ±3%, el 43% (mediana) del movimiento ya venía en el hueco de apertura.
- Por ciclo de tasas ($/día): subidas 2015–18 +17; bajadas 2019–20 +14; tasa cero +39; subidas 2022–23 +61; pausa y bajadas 2023–26 +18; subidas 2026 +75 (solo 45 días).

## Límites
No se midió el texto de las noticias: Claude conoce el desenlace y sería trampa. Medir la lectura en vivo exige anotar la predicción antes de abrir. T2, T6, T8 y T9 usan el signo del hueco. Neon no la ha auditado (cuota agotada el 23-dic).
