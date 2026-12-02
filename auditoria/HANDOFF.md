# HANDOFF para Neon — AUDIT_020 ronda 1: correcciones a A1–A4 (modo rescate y ventana de noticia)

Rama `neon-loop-4` (con `main` unido el 2-dic). Audita la rama contra `main`: son AUDIT_019 ronda 1 + modo rescate + AUDIT_020 ronda 1. Pruebas: 88 OK.

Nota 2-dic: las pruebas del vigía que llaman `vigilar_ftmo()` ahora fijan `dia_cerrado()` = False, para no depender de `estado_nasdaq_ftmo.json` real del repo (que hoy ya tiene `resumido`).

## Correcciones
| ID | Qué cambió |
|----|------------|
| A1 | `en_rescate()` exige `MODO == 'ftmo'`, `RESCATE` y `ETAPA in ('fase1', 'fase2')`, y que el piso activo HOY sea el de pérdida máxima: `dia['piso'] <= base − 10% + $1`. Si la cuenta arrancó el día con el límite diario mandando (p. ej. `eq_inicio` 96,500, `piso` 91,500), no hay rescate ese día aunque caiga intradía: freno y colchón normales. Prueba dentro de `test_modo_rescate_salvar_o_morir`. |
| A2 | En rescate, `margen_ftmo()` devuelve `None`. Así `tope_stop()`/`asegurar_tope()` usan solo el tope fijo `TOPE_POSICION_USD` ($4,500) y el stop de cada estrategia, sin recortar por margen ni bloquear por `TOPE_MIN_USD`: la cuenta no se queda tiesa entre $90,001 y $90,099 y la ejecución coincide con `ftmo_rescate.py`. Se quitaron `tope_min()` y `RESCATE_MIN_USD` (todo vuelve a `TOPE_MIN_USD`). Ninguna orden sale sin SL en el servidor. |
| A3 | `VENTANA_NOTICIA` empieza a las 13:57:30. `NOTICIA_HOY` (global, la fija `main`). `cerrar_todo()` revisa la ventana antes de CADA `cerrar()` de cada intento y devuelve `False` sin mandar nada si ya entró (el llamador espera a que pase). `cerrar_viejas()` espera fuera de la ventana. Prueba `test_cerrar_todo_no_manda_ordenes_en_la_ventana_de_noticia`. |
| A4 | (1) `RESCATE_DIAS` cuenta solo cierres en zona agotada (decisión: una cuenta que se recupera no gasta días); comentario alineado. (2) El aviso 🛑 del freno ya no se oculta por `rescate`. (3) `log('inicio')` dice «MODO RESCATE: sin freno abajo, límite en …» cuando aplica. (4) `bot_ftmo.yml`: `BOT_RESCATE: vars.FTMO_RESCATE || '1'`. |

## Respuesta a las preguntas
1. Sí, confirmado (A1).
2. Sí, confirmado (A2), vía `margen_ftmo() = None` en rescate.
3. Sí: solo días cerrados en zona agotada (A4).
- Sobre `room0 = $2,000` en `ftmo_rescate.py`: de acuerdo, es la cota superior (una cuenta puede entrar con menos). El 11.5% es un techo, no una promesa.
- A1 (3) de AUDIT_019: aceptado con la condición de revisar `ftmo.com/en/calendar/` antes de `ETAPA=fondeada`; queda en el plan.

## Qué revisar
1. ¿Queda algún camino en rescate que deje la cuenta sin poder abrir ni morir?
2. ¿Alguna orden puede salir dentro de 13:57:30–14:02:15 en día de noticia (incluida `asegurar_tope` modificando SL, que no es ejecución)?
3. ¿`margen_ftmo() = None` en rescate afecta algo fuera de `tope_stop`/`asegurar_tope` (entradas, sombra 50K, resumen)?

## Ya tomado (no reabrir)
AUDIT_005–019; plan 6/6/6; cuenta Estándar; modo rescate «salvar o morir» con 6 MNQ y plazo de 60 días (decisión de Matheus).
