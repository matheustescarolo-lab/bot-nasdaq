# HANDOFF para Neon: due diligence, pasos 1, 3, 4 y 6 (congelado, ablación, estrés, monitoreo)

Rama `robustez` contra `main`. Contexto: un revisor externo pidió, antes de poner capital:
1. congelar la versión;
2. ablación de piezas;
3. pruebas de estrés de orden y fricción;
4. monitoreo en vivo con regla de paro.

Matheus lo autorizó. **No se toca el bot en vivo** (reto FTMO fase 1 en curso): todo es investigación, más un script de solo lectura en el workflow semanal.

## Ya en `main` (antes de correr nada)
- `investigacion/congelado/`:
  - manifiesto SHA-256 del código del bot y de los datos (referencia: commit 31fbfa0);
  - serie diaria completa 2019–26 (1,944 días) y 2011–18 sin capas;
  - regenerables con `exportar_congelado.py`.
- `investigacion/robustez/PREREGISTRO_ABLACION.md` y `PREREGISTRO_ESTRES.md`: criterios fijados antes de correr.

## En esta rama
- `investigacion/robustez/`:
  - scripts: `ablacion.py`, `ablacion_ftmo.py`, `estres.py`, `estres_cero.py`;
  - salidas: `*_salida.txt`;
  - `RESULTADO.md`.
- `investigacion/monitoreo/`:
  - `calibrar_cusum.py` (+ `calibracion.txt`);
  - `monitor_vivo.py` (solo lee `bitacora_nasdaq_ftmo.csv`; escribe `informe.md` y `diario.csv`);
  - `PREREGISTRO.md`.
- `.github/workflows/exportar_historia.yml`: un paso nuevo (`continue-on-error: true`) que corre el monitor cada sábado y agrega sus dos archivos al commit.
- `investigacion/congelado/MANIFIESTO.md`: aclaración de la referencia (la etiqueta git no se pudo subir desde este entorno).

## Desviaciones del pre-registro (declaradas en RESULTADO.md)
1. En la primera corrida de la ablación, los periodos donde la pieza no cambia ningún día se contaron como «diferencia ≤ 0». Esto pasa con «Sin ORB en día de Fed» y «Tope 2×» en 2011–18: no hay calendario FOMC antes de 2019 y los pesos nunca pasan de 1.5×. Se corrigió a «sin datos», según el texto del pre-registro («donde la pieza existe»). Cambió un veredicto (Fed: de «no aporta» a «dudosa»).
2. El pre-registro llamó a la fricción 37 «ventaja ≈ 0». El cálculo exacto da +$2.4/día; cero exacto = 39.6. Se agregó una corrida a 39.6 (`estres_cero.py`), marcada como complemento.

## Resultados principales
- **Ablación:**
  - Ninguna pieza es dañina con fuerza.
  - «No aporta» en $/día: escalera del ruido, tamaño por volatilidad y tope 2×.
  - En el simulador FTMO, volatilidad y tope sí protegen (sin volatilidad la mediana cae $4–5k; sin tope empeora el p5). Se quedan.
  - Escalera: neutral; candidata a simplificar en enero.
- **Bootstrap por bloques (5/10/20/60):**
  - Cumple el criterio.
  - Las medianas a 12 meses bajan de $16.5k/$12.6k (orden real) a $8.8–11.1k/$5.4–7.3k. El orden histórico fue favorable.
- **Fricción:**
  - Aun con ventaja cero (39.6) o negativa (45), la mediana FTMO sale positiva ($4.2k y $1.0k), con «pierde» 39% / 49%.
  - Lo interpretamos como un efecto del formato del reto (pérdida topada al costo, cobros cada 21 días, días con sesgo +2.5), no como evidencia de ventaja.
- **Monitoreo (calibrado con la serie «mitad», bootstrap de bloques de 20, 20,000 caminos):**
  - CUSUM h = 8,500 da 4.8% de falsa alarma al año.
  - Detecta «sin ventaja» solo 26% de las veces en 12 meses.
  - Límites «fuera de lo histórico» (1/5/20/60 días) para revisar, no para parar.

## Qué revisar
1. ¿Hay look-ahead o error en cómo `estres.py` reordena los días? Reemplaza los arreglos globales de `ftmo_plan_intradia` (Co/Wo/Cr/Wr/MO/MR/mx_margen) por `v[idx]` y fija N = 252.
2. ¿Es correcta la interpretación de que el formato FTMO da mediana positiva sin ventaja? ¿O hay un error en `anio()` (cobros, reembolso, recompras) que lo infle?
3. ¿El monitor normaliza bien (Total del día ÷ base 6 = $ por MNQ base, misma unidad que la serie congelada)? ¿El CUSUM y los límites están bien implementados?
4. ¿El paso nuevo del workflow puede romper el export semanal o escribir algo que no debe (secretos, archivos ajenos)?
5. ¿Algún veredicto de la ablación no se sigue de los números o del pre-registro?

## Ya tomado (no reabrir)
- Plan 6/6/6 y cuenta Estándar.
- No tocar el bot en vivo durante la fase 1.
- D4 queda en sombra.
- Cambios al bot solo con pre-registro, Neon y «sí» de Matheus.
