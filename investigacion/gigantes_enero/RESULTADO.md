# Gigantes ×1.5 contra ×1: RESULTADO (23-dic-2026)

Criterio en `PREREGISTRO.md` (commit db73644, subido antes de la descarga). Salida completa en `salida.txt`.

## Veredicto: NO DECIDE → sigue ×1.5
| $/día por MNQ base, fricción $14 | Días parecidos a hoy (1,210) | Todo 2011–18 (1,951) |
|---|---|---|
| Lista del bot (312 días de gigantes) | **−0.22 (t −0.21)**, percentil 43% | −0.38 (t −0.44), percentil 51% |
| Lista de época (218 días) | +0.27 (t +0.35) | +0.43 (t +0.61) |

- **La capa no se confirma fuera de los años con que se diseñó:** en 2011–18 se comporta como un calendario al azar. Tampoco resta con claridad.
- El rango del 95% en días parecidos va de unos −2.2 a +2.0 $/día: no descarta un efecto pequeño en ningún sentido.
- Las dos listas dan signos opuestos, las dos cerca de cero.
- Por año (recálculo): solo 2018 suma claramente (+1,624 por MNQ); 2011–17 juntos restan unos 2,200.
- ×1.25: +0.19 (t +0.32) en días parecidos; +1.90 (t 2.3) en 2019–26; +0.39 (t 0.2) en 2025–26. Tampoco es concluyente.
- Fase 1 desde +$3,314.52 (pasa / se quema): días 2019–26, ×1.5 76.0% / 22.1% y ×1 75.4% / 21.8%; días 2025–26, ×1.5 57.8% / 42.1% y ×1 59.8% / 40.1%.

## Calidad de los datos
- 17 empresas con ~4 reportes por año. ASML tiene 9 de unos 32 en 2011–18; sin ASML el resultado no cambia (−0.07 → +0.09 en el recálculo).
- Se descartan los presentados en horario de bolsa (casi todos de Intel y Costco), igual que el bot.
- `recalculo.py` es código aparte, sin `prueba.py` ni `contexto.py`: −0.07 (t −0.07) y −0.30 (t −0.34). La diferencia viene de qué sesiones entran en el cálculo de volatilidad (1,188 días contra 1,210).

## Qué se hace
Nada en el bot. Regla del proyecto: solo se quita lo que resta. Se sigue midiendo en vivo en la temporada de enero y febrero, sabiendo que esos pocos días no bastarán para decidir.

## Auditoría de Neon (AUDIT_004: APROBADO CON CAMBIOS) y auditoría de Claude a Neon
- **B1 (rutas fijas en `recalculo.py`): corregido.**
- Su lectura del signo en `bot_nasdaq.py:982` es correcta.
- **Neon no vio** que el azar del placebo reparte los días sueltos, y los reportes vienen en racimos. Repetido corriendo el calendario entero: percentil 47% (lista del bot) y 62% (lista de época). El veredicto no cambia.
