# Ronda 12-b: ¿D1 y D4 existen fuera del Nasdaq? PRE-REGISTRO (12-dic-2026, escrito antes de correr)

Objetivo: conseguir evidencia nueva e independiente para las 2 candidatas, sin esperar 6 meses de papel.

Datos: HistData 5 min (ramas `datos-mundo-g1/g2`), 2011–2026, con 7 índices:
- S&P 500 (spx), DAX (grx), CAC 40 (frx), FTSE 100 (ukx), ASX 200 (aux), Hang Seng (hkx), Nikkei 225 (jpx).

Se excluye el Euro Stoxx 50 (etx) porque los datos terminan en 2019 y su nivel de precio luce roto. Se vio antes de correr y no por el resultado.

Barra diaria: de 17:00 a 17:00 (hora del archivo), como el día de futuros. Mismo código de reglas que `meseta.py` (D1 IBS < 0.2; D4 3 cierres bajistas, salida en el 1.er cierre alcista o a los 5 días).

Retornos en % del nominal:
- costo 0.02% por operación completa;
- swap 6%/360 por noche calendario.

Se reporta el retorno diario medio (en pb) y su t.

**Pasa (por estrategia) si se cumplen las tres:**
1. El promedio de los 7 índices (igual peso, serie diaria) es positivo en 2011–18 Y en 2019–26.
2. Al menos 5 de 7 índices son positivos en todo el periodo.
3. t ≥ 2 del promedio en todo el periodo.

Parámetros fijos, sin vecinos: es una prueba de confirmación.
