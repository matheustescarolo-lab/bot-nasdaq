# HANDOFF para Neon: prueba de los días de gigantes ×1.5 contra ×1

Rama `gigantes-enero` contra `main`. Pedido de Matheus (23-dic-2026). **No cambia el bot, ni `contexto.py`, ni los flujos de GitHub.** Trae investigación y una línea nueva en el informe semanal.

## 1. La prueba (`investigacion/gigantes_enero/`)
- `PREREGISTRO.md`: el criterio se cambió antes de tener los datos, por una objeción de Matheus: 2011–18 se parece a hoy en movimiento, no en ventaja. Orden de los commits: 607562b (primera versión), db73644 (criterio final), 28d50f3 (descarga), y después los datos.
- `prueba.py`: motor del proyecto para 2011–18 y 2019–26. Reproduce el control conocido (+3.40, t 2.3).
- `reportes_sec.csv`: 1,317 presentaciones públicas de la SEC (`bajar_sec.py`; el proceso de descarga ya se quitó de la rama).
- `recalculo.py`: segundo cálculo escrito aparte.
- `RESULTADO.md`: **no decide**. Lista del bot −0.22 $/día (t −0.21, percentil 43%); lista de época +0.27 (t +0.35). Recomendación: sigue ×1.5.

## 2. Regla del deslizamiento del ruido (`investigacion/monitoreo/`)
Aprobada por Matheus el 23-dic. Mide la entrada contra el cierre de la vela del chequeo. Con 15 entradas y media > 3 pts, se revisa. Con 30, media > 3 y t ≥ 1.65, se propone bajar el ruido a la mitad. Se suavizó después de ver 14 entradas, y así queda escrito. El monitor solo escribe el informe: no opera.

## Preguntas
1. ¿Hay fuga de futuro o error en `calendario_sec`, en el emparejamiento con la sesión siguiente o en el placebo?
2. ¿El criterio final se puede leer como hecho a la medida del resultado? El orden de los commits es la prueba en contra.
3. ¿«No decide → sigue ×1.5» es una conclusión justa, o los datos piden bajar a ×1.25 o ×1?
4. ¿La línea nueva del monitor lee bien el signo en compras y ventas?
5. ¿Algo impide fusionar?
