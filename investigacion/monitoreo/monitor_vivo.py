"""Monitoreo semanal del bot en vivo (paso 6 de la due diligence). NO opera ni toca el bot: solo lee la bitácora y escribe un informe.
Reglas pre-registradas en PREREGISTRO.md (umbrales de calibrar_cusum.py con la serie congelada). Autorizado por Matheus el 12-dic-2026."""
import os, re, numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
DESDE = '2026-12-02'                       # inicio del reto FTMO (fase 1) en cuenta real de FTMO
MU_REAL, MU_MITAD, SIGMA = 23.40, 18.38, 345.4      # $/día por MNQ base (serie congelada)
M_CUSUM, H_CUSUM = 9.19, 8500.0
LIM = {1: -1367, 5: -2291, 20: -3573, 60: -5441}    # peor suma móvil histórica («mitad»), por MNQ base
num = lambda s: float(s.replace(',', '').replace('+', ''))

b = pd.read_csv(os.path.join(RAIZ, 'bitacora_nasdaq_ftmo.csv'))
b['fecha'] = pd.to_datetime(b.hora_UTC).dt.strftime('%Y-%m-%d')
filas = []
for _, r in b[b.evento == 'resumen'].iterrows():
    t = str(r.detalle); m = re.search(r'Total del día: ([+\-]?[\d,]+\.\d+) USD', t); e = re.search(r'Cuenta: \$([\d,]+\.\d+)', t)
    f = re.search(r'— (\d\d)-(\d\d)-(\d{4})', t); base = re.search(r'base ([\d.]+) MNQ', t)
    if m and f:
        filas.append(dict(fecha=f'{f[3]}-{f[2]}-{f[1]}', total=num(m[1]), equity=num(e[1]) if e else np.nan, base=float(base[1]) if base else 6.0,
                          opero=('operación' in t)))
D = pd.DataFrame(filas).drop_duplicates('fecha', keep='last').sort_values('fecha')
D = D[D.fecha >= DESDE].reset_index(drop=True); D['por_base'] = D.total/D.base
y = D.por_base.values; n = len(y)

L = ['# Monitoreo semanal del bot en vivo', '',
     f'Generado automáticamente cada sábado · reto FTMO desde {DESDE} · reglas en `PREREGISTRO.md` · este informe no cambia nada del bot.', '']
if n == 0:
    L += ['Sin días registrados todavía.']
else:
    ini = 100_000.0; cuadra = abs((ini + D.total.sum()) - D.equity.iloc[-1]) < 1.0
    op = D[D.opero]; g = op.total[op.total > 0]; p = op.total[op.total < 0]
    se = SIGMA/np.sqrt(n); S = 0.0
    for v in y: S = max(0.0, S + (M_CUSUM - v))
    romp = [f'{w} días ({pd.Series(y).rolling(w).sum().min():,.0f} < {LIM[w]:,})' for w in LIM if n >= w and pd.Series(y).rolling(w).sum().min() < LIM[w]]
    estado = 'ROJO: la alarma estadística (CUSUM) se disparó' if S > H_CUSUM else ('AMARILLO: pérdida fuera de lo histórico en ' + ', '.join(romp) if romp else 'VERDE: dentro de lo esperado')
    L += [f'## Estado: {estado}', '',
          '| Dato | Valor |', '|---|---|',
          f'| Días con resumen | {n} (operó en {len(op)}) |',
          f'| Resultado acumulado | ${D.total.sum():+,.2f} · equity ${D.equity.iloc[-1]:,.2f} · {"cuadra con la equity" if cuadra else "NO CUADRA con la equity: revisar"} |',
          f'| Promedio por MNQ base | ${y.mean():+.2f}/día (esperado: realista ${MU_REAL}, mitad ${MU_MITAD}) |',
          f'| Rango del 95% con {n} días | ±${1.96*se:,.0f}: con tan pocos días no se puede distinguir ventaja de suerte |',
          f'| Días ganadores / perdedores | {len(g)} / {len(p)} (histórico: 41% ganadores, ganancia media +$322, pérdida media −$156 por MNQ base) |',
          f'| CUSUM | {S:,.0f} de {H_CUSUM:,.0f} (alarma si lo pasa) |',
          f'| Peor día por MNQ base | ${y.min():+,.0f} (límite histórico {LIM[1]:,}) |', '']
ent = b[(b.evento == 'entrada') & (b.fecha >= DESDE)]
sl = [num(m[1]) for m in (re.search(r'deslizamiento ([+\-]?[\d.]+) pts', str(t)) for t in ent.detalle) if m]
# Regla del ruido aprobada por Matheus el 23-dic-2026 (PREREGISTRO.md): entrada contra el cierre de la vela del chequeo, positivo = peor
dr = []
for _, r in ent[ent.estrategia == 'Zona de ruido'].iterrows():
    m = re.search(r'cierre ([\d,]+\.\d+)', str(r.detalle))
    if m: dr.append((1 if r.lado == 'compra' else -1)*(float(r.precio) - num(m[1])))
nr, mr = len(dr), (np.mean(dr) if dr else 0.0); tr = mr/(np.std(dr, ddof=1)/np.sqrt(nr)) if nr > 2 and np.std(dr) > 0 else 0.0
regla = ('REDUCIR el ruido a la mitad (con Neon y el «sí» de Matheus)' if nr >= 30 and mr > 3 and tr >= 1.65 else
         'REVISAR con Matheus, sin cambiar el tamaño' if nr >= 15 and mr > 3 else 'sin acción')
mercado = ent.detalle.str.contains('a mercado', na=False).sum()
rec = ((b.evento == 'reconexion') & (b.fecha >= DESDE)).sum(); err = ((b.evento == 'error') & (b.fecha >= DESDE)).sum()
inc = (b.evento.eq('aviso') & b.detalle.str.contains('contexto incompleto|SIN CONTEXTO', na=False) & (b.fecha >= DESDE)).sum()
L += ['## Ejecución', '',
      f'- Entradas: {len(ent)} · a mercado (sin orden pendiente): {mercado}.',
      f'- Deslizamiento medio: {np.mean(sl) if sl else 0:+.2f} pts (≈ ${2*np.mean(sl) if sl else 0:+.2f} por MNQ; la simulación base descuenta $3 por MNQ por operación en el rango de 30 min y $4 en el ruido, en total; por eso los escenarios «realista» y «mitad» suman $14 y $19.5 más por contrato por día).',
      f'- Zona de ruido contra el cierre de la vela: {mr:+.2f} pts de media en {nr} entradas (t {tr:.1f}) → {regla}. Se revisa a las 15 y se decide a las 30.',
      f'- Reconexiones de MT5: {rec} · errores: {err} · días con contexto incompleto: {inc}.', '',
      '## Qué hacer según el estado', '',
      '- VERDE: nada.',
      '- AMARILLO: revisar con Claude y Neon qué pasó. No se cambia nada sin el «sí» de Matheus.',
      '- ROJO: pausar la cuenta propia y no comprar retos nuevos hasta revisar. En FTMO la pérdida máxima ya está acotada al costo del reto.', '',
      'Importante: la alarma estadística es lenta a propósito (máx. 5% de falsas alarmas al año). La protección principal es el presupuesto máximo de pérdida y los límites de FTMO.']
os.makedirs(AQUI, exist_ok=True)
open(os.path.join(AQUI, 'informe.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
D.to_csv(os.path.join(AQUI, 'diario.csv'), index=False)
print('\n'.join(L))
