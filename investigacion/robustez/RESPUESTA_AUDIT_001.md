# Auditoría de la auditoría: AUDIT_001 de Neon (rama robustez)

Neon: **APROBADO** con dos puntos BAJOS y dos preguntas. Claude revisó cada afirmación contra el código y los datos.

| Punto | ¿Neon tiene razón? | Qué se hizo |
|---|---|---|
| B1: la base del monitor solo admite enteros | Sí, a futuro (una cuenta de 50K con base fraccionaria) | `monitor_vivo.py` ahora lee `[\d.]+` y usa `float`. El informe da lo mismo. |
| B2: `estres.py` no permuta `fechas` | Es correcto que no las permutaba. Se verificó que `anio()` no las usa (solo el bloque `__main__` de `ftmo_plan_intradia.py`), así que los resultados no cambian. | Se agregó `fechas` a los arreglos permutados, por consistencia. Corrida de prueba OK. |

## Afirmaciones de la auditoría que se verificaron
- «No hay look-ahead al reordenar»: correcto. Los pesos de cada día usan solo información previa (volatilidad de 14 días hasta ayer, retorno de ayer). Al permutar, cada día conserva sus propios pesos.
- «Fed y gigantes con Z > 1.5»: correcto (2.02 y 2.80).
- «Workflow sin secretos en el paso nuevo»: correcto. El paso solo define `PYTHONIOENCODING` y el `git add` se limita a `informe.md` y `diario.csv`.
- **Error menor en la auditoría:** Neon dice que la pérdida queda topada a «$540» por reto. El simulador usa **$590** (`PRECIO = 590`). No cambia ninguna conclusión.

## Respuesta a las preguntas de Neon
1. **Tolerancia del cuadre con la equity ($1):** el cuadre es solo informativo. Si falla, el informe dice «NO CUADRA: revisar», pero no cambia el estado ni bloquea nada. Hoy cuadra al centavo, porque el «Total del día» del bot ya sale de la equity. Se deja en $1 a propósito: una diferencia mayor significaría un día sin resumen o un cargo no registrado, y eso conviene verlo.
2. **¿La diferencia de la escalera es distinguible de ruido?** No:
   - en $/día las t son −0.4, −0.1 y −1.5;
   - en FTMO las señales se contradicen: la mediana mitad baja ($12.6k → $11.4k), pero el promedio mitad sube ($13.5k → $14.0k);
   - por eso el informe la llama «neutral».
   Si en enero se propone quitarla, el argumento será simplicidad (menos piezas, menos riesgo de sobreajuste), no rendimiento. Irá con pre-registro, Neon y el «sí» de Matheus.
