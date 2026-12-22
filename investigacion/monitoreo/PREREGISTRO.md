# Paso 6: monitoreo en vivo. PRE-REGISTRO (12-dic-2026)

Pedido por la due diligence («regla de paro» y «comparar vivo contra simulado»), autorizado por Matheus («te doy permiso de todo»). El script `monitor_vivo.py` corre cada sábado dentro de `exportar_historia.yml`. **No opera, no toca el bot ni sus parámetros:** solo lee `bitacora_nasdaq_ftmo.csv` y escribe `informe.md` y `diario.csv`.

## Datos
- **Desde:** 2026-12-02 (inicio del reto FTMO en cuenta de FTMO). Los días de demo previos no cuentan.
- **Dato diario:** el «Total del día» del resumen ÷ la base (6) = $ por MNQ base. Es la misma unidad que la serie congelada.
- **Chequeo de cuadre:** $100,000 + suma de los días debe igualar la equity del último resumen.

## Umbrales (fijos)
Salen de `calibrar_cusum.py` con la serie congelada: bootstrap por bloques de 20 días, 20,000 caminos, semilla fija. Salida en `calibracion.txt`.

- **Nivel esperado aceptable («mitad»):** $18.38/día por MNQ base.
- **CUSUM a la baja**, con referencia $9.19 (mitad entre «mitad» y cero) y umbral h = 8,500.
  - Falsa alarma ≤ 5% en 12 meses (4.8%) si el bot rinde «mitad».
  - Si el bot NO tiene ventaja, avisa en 12 meses solo el 26% de las veces. Si pierde $20/día por MNQ base, el 67%.
  - **Conclusión honesta:** la estadística sola tarda en detectar un bot sin ventaja. La protección real es el presupuesto máximo de pérdida y los límites de FTMO.
- **Límites «fuera de lo histórico»** (peor suma móvil de 2019–2026 en escenario «mitad», por MNQ base):
  - 1 día: −1,367
  - 5 días: −2,291
  - 20 días: −3,573
  - 60 días: −5,441
  - Romper alguno no prueba nada (pasa 16% de los años aun con ventaja); obliga a revisar.

## Estados y acciones
- **VERDE:** nada.
- **AMARILLO** (rompe un límite histórico): revisión con Claude + Neon.
- **ROJO** (CUSUM): pausar cuenta propia y no comprar retos nuevos hasta revisar.
- Cualquier cambio al bot requiere nuevo pre-registro, Neon y el «sí» de Matheus.

## Ejecución
Se reporta:
- deslizamiento medio de las entradas, entradas a mercado, reconexiones, errores y días sin contexto completo.

## Regla del deslizamiento del ruido (aprobada por Matheus el 23-dic-2026)
- **Medida:** precio de entrada menos cierre de la vela del chequeo, con signo (positivo = peor), spread incluido.
- **Con 15 entradas:** si la media pasa de 3 pts, se revisa sin cambiar el tamaño.
- **Con 30 entradas:** ruido a la mitad si la media pasa de 3 pts y t ≥ 1.65. Ese cambio pasa por Neon y el «sí».
- Reemplaza a «> 3 pts con ≥15 entradas → mitad». Se suavizó después de ver 14 entradas (media +4.4): con esa dispersión, 15 no distinguen el azar.

Pendiente para enero (laptop): una réplica del bot sobre las velas reales de Tickmill (`historia_ustec_m5.csv`) para comparar día por día lo simulado contra lo real.
