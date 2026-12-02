# HANDOFF para Neon — AUDIT_019: cuenta FTMO Estándar (comprada el 1-dic)

Matheus compró el FTMO 2-Step **100K Estándar** (no Swing, €167 más barata). Audita `git diff c0deb72..HEAD -- '*.py' .github/`.

## Diferencias Estándar vs Swing (verificadas en FAQ de FTMO)
- **Evaluación (fase 1 y 2):** sin restricciones de noticias ni de overnight/fin de semana, igual que Swing.
- **Cuenta fondeada Estándar:**
  - Prohibido abrir o cerrar operaciones (incluido SL/TP) 2 min antes y después de noticias restringidas.
  - No se puede mantener posiciones overnight (> 2 h tras el cierre) ni el fin de semana. El bot cierra todo a las 15:55, así que no aplica.
- **Apalancamiento:** 1:100 en Estándar (1:30 en Swing). El bot calcula el margen con 1:15, más conservador.

## Cambios
1. `cierre_por_noticias(contexto, hoy)` (`bot_nasdaq.py`). Solo con `CUENTA=ftmo`, `ETAPA=fondeada` y `FTMO_TIPO=estandar`: en día de decisión de la Fed (contexto o la lista `FOMC` propia), día de minutas de la Fed, o sin contexto (por prudencia), el cierre del día pasa a las 13:55 y el bot no opera más.
   - Las noticias restringidas de EE. UU. en horario de bolsa son la Fed y las minutas (14:00 NY). NFP, CPI, PIB y desempleo salen a las 8:30, con el bot sin posiciones.
   - En el tramo de la tarde, `hasta` se recalcula a 13:58.
2. `modo_netting(acc)`: si la cuenta FTMO compensa posiciones (netting), ORB y ruido en lados opuestos se anularían. En FTMO el bot no opera y avisa; en Tickmill solo avisa. `--prueba` muestra el modo de la cuenta, la etapa y el tipo.
3. `bot_ftmo.yml`: `BOT_FTMO_TIPO: vars.FTMO_TIPO || 'estandar'`.
4. Pruebas: `test_cierre_por_noticias_solo_en_estandar_fondeada` y `test_modo_netting`. 83 OK.

## Qué revisar
1. ¿La regla cubre todas las noticias restringidas de FTMO que caen entre 9:30 y 16:00 NY para US100.cash? Si falta alguna, ¿cuál y a qué hora?
2. ¿Puede quedar alguna orden o stop vivo después de las 13:55 (por ejemplo, órdenes pendientes del ORB o el stop del ruido)? `cerrar_todo` debería cancelarlas.
3. ¿El cambio de `cierre`/`hasta` rompe el resumen único del día o el tramo de la mañana?
4. ¿`modo_netting` puede dar un falso positivo con el MT5 real o el de mentira?

## Ya tomado (no reabrir)
AUDIT_005–018; plan 6/6/6; la compra de la cuenta Estándar.
