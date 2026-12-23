# Ronda 20: ¿qué noticias y eventos le sirven al bot? PRE-REGISTRO (23-dic-2026, antes de correr)

Pregunta de Matheus: cuánto afectan al bot las polémicas de empresas (Nvidia), la política y los eventos, y si algún día o semana se puede decidir con eso. No toca el bot.

**Ya descartado antes (no se repite):** CPI y NFP como días especiales del bot, datos de las 10:00, silencio de la Fed, riesgo geopolítico (GPR), incertidumbre política (EPU), sentimiento de Stocktwits, amplitud, VIX9D, vencimientos y fin de mes. **Ya en el bot:** Fed, reportes de gigantes, caída de ayer.

## Datos
Nasdaq y 34 acciones, velas de 5 min, 2019 → 17-nov-2026. La noticia se mide por su huella antes de abrir (hueco de apertura) o el día anterior: no se usa el texto, porque Claude ya sabe cómo terminó cada historia y sería hacer trampa.
Bot = rango + ruido, 1 MNQ por pata, precio constante de 25,000, costos $10/$11, sin capas. Dirección = apertura → 15:55 en pb, con el signo del hueco (positivo = el precio siguió a la noticia).

## Pruebas
| # | Evento | Qué se mide |
|---|---|---|
| T1 | Hueco del Nasdaq ≥ 1% (noticia grande de madrugada) | bot |
| T2 | igual | dirección |
| T3 | Nvidia se movió ≥ 5% ayer | bot hoy |
| T4 | Nvidia abre con hueco ≥ 3% | bot hoy |
| T5 | Nvidia abre con hueco ≥ 3% y el resto está tranquilo (mediana < 0.7%): polémica solo de Nvidia | bot hoy |
| T6 | Los días de T4 | dirección, con el signo de Nvidia |
| T7 | 5 o más de las 34 acciones con hueco ≥ 3%: noticia de todo el sector | bot |
| T8 | Días de CPI | dirección |
| T9 | Días de empleo (NFP) | dirección |
| T10 | Día siguiente a la Fed | bot |
| T11 | Los 5 días tras un movimiento de Nvidia ≥ 8% | bot |
| T12 | Ciclo de subidas de tasas (16-dic-2015→19-dic-2018, 16-mar-2022→26-jul-2023, desde 16-sep-2026) contra el resto, 2013–26 | bot |

## Criterio
Sirve si |t| ≥ 2.9 (12 intentos) contra los demás días y el mismo signo en 2019–22 y 2023–26. En T11 y T12 el error se calcula por bloques de 20 días. Entre 2 y 2.9: a observación. Menos: no sirve.
