"""
CONTEXTO DIARIO — baja de páginas financieras gratuitas lo que importa para el Nasdaq HOY y lo guarda en contexto/AAAA-MM-DD.json
y contexto/hoy.json. No opera. Si una fuente falla, sigue con las demás.
  - Calendario económico de EE. UU. (ForexFactory, impacto alto y medio): Fed, CPI, empleo, PCE, PIB, ventas…
  - Reportes de resultados de los gigantes del Nasdaq-100: ayer tras el cierre y hoy. Fuente: nasdaq.com; si falla, la SEC (EDGAR, 8-K punto 2.02).
  - Futuros del Nasdaq y del S&P y VIX antes de la apertura (Yahoo Finance).
  - Titulares (CNBC).
  - Flujo: DIX/GEX de SqueezeMetrics y posicionamiento semanal de fondos (COT de la CFTC). Solo se anotan (sombra).
Marcas que usa el bot: decision_fed (no opera el rango de 30 min), y las demás quedan anotadas para el laboratorio.
"""
import os, json, re, gzip, time, datetime as dt, urllib.request, xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
NY, MX = ZoneInfo('America/New_York'), ZoneInfo('America/Mexico_City')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36',
      'Accept': 'application/json, text/plain, */*'}
GIGANTES = ['NVDA', 'MSFT', 'AAPL', 'AMZN', 'GOOGL', 'GOOG', 'META', 'AVGO', 'TSLA', 'NFLX', 'COST', 'AMD', 'PLTR', 'ASML', 'ADBE']


def bajar(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def calendario(hoy):
    datos = json.loads(bajar('https://nfs.faireconomy.media/ff_calendar_thisweek.json'))
    out = []
    for e in datos:
        if e.get('country') != 'USD' or e.get('impact') not in ('High', 'Medium'):
            continue
        t = dt.datetime.fromisoformat(e['date'])
        if t.astimezone(NY).date() != hoy:
            continue
        out.append(dict(hora_mx=t.astimezone(MX).strftime('%H:%M'), hora_ny=t.astimezone(NY).strftime('%H:%M'), evento=e.get('title'), impacto=e.get('impact'),
                        estimado=e.get('forecast'), anterior=e.get('previous')))
    return sorted(out, key=lambda x: x['hora_mx'])


REPORTES_FILAS = {}


def reportes(fecha):
    """nasdaq.com y, si no responde, la SEC. Si las dos fallan, lanza error (queda como «contexto incompleto», nunca como «sin reportes»)."""
    if not FALLO_NASDAQ:
        try:
            r = reportes_nasdaq(fecha); FUENTE_REPORTES[str(fecha)] = 'nasdaq.com'
            return r
        except Exception as e:
            FALLO_NASDAQ.append(f'{type(e).__name__}: {e}'[:120])            # no se vuelve a esperar otros 20 s por la segunda fecha
    try:
        r = reportes_sec(fecha); FUENTE_REPORTES[str(fecha)] = 'sec.gov'
        return r
    except Exception as e:
        raise RuntimeError(f'nasdaq.com ({FALLO_NASDAQ[0]}) y sec.gov ({type(e).__name__}: {e})'[:190])


def reportes_nasdaq(fecha):
    d = json.loads(bajar(f'https://api.nasdaq.com/api/calendar/earnings?date={fecha:%Y-%m-%d}'))
    if not isinstance(d, dict) or not isinstance(d.get('data'), dict):   # respuesta rara (bloqueo, {"data": null}, cambio de formato):
        # que quede como error, no como «sin reportes» (AUDIT_017 A4)
        raise ValueError(f'respuesta inesperada de nasdaq.com: {str(d)[:120]}')
    filas = ((d.get('data') or {}).get('rows')) or []
    REPORTES_FILAS[str(fecha)] = len(filas)              # salud de la fuente: un día hábil normal trae decenas de empresas
    out = []
    for f in filas:
        sym = (f.get('symbol') or '').upper()
        if sym in GIGANTES:
            out.append(dict(simbolo=sym, hora=f.get('time'), estimado_eps=f.get('epsForecast'), nombre=f.get('name')))
    return out


# --- Respaldo: SEC EDGAR (oficial, sin clave, en tiempo real). Validado el 22-dic-2026 contra reportes_gigantes.csv: 321 de 323 reportes el mismo día
# (las 2 diferencias son de Costco en 2022, que presentó el 8-K al día siguiente) y ASML 31 de 32. Solo sabe lo YA presentado: no anuncia lo que saldrá hoy tras el cierre.
CIK = dict(NVDA=1045810, MSFT=789019, AAPL=320193, AMZN=1018724, GOOGL=1652044, META=1326801, AVGO=1730168, TSLA=1318605, NFLX=1065280,
           COST=909832, AMD=2488, PLTR=1321655, ASML=937966, ADBE=796343)            # GOOG y GOOGL son la misma empresa
FUENTE_REPORTES, FALLO_NASDAQ, SEC_CACHE, SEC_FALLAS, SEC_INICIO = {}, [], {}, {}, []
SEC_PLAZO = 40            # segundos para toda la SEC: si responde a unas y se cuelga con otras, no gastar 14 esperas de 10 s (AUDIT_002)


def contacto_sec():
    """La SEC exige nombre y correo real de contacto (sin eso responde 403 «Undeclared Automated Tool»; comprobado desde GitHub el 22-dic-2026).
    Va en el secreto SEC_CONTACTO porque el repositorio es público. Nunca se imprime."""
    c = ' '.join((os.environ.get('SEC_CONTACTO') or '').split())
    if '@' not in c:
        raise RuntimeError('falta el secreto SEC_CONTACTO (nombre y correo)')
    return c


def sec_presentaciones(sym):
    """[(formulario, puntos, hora de aceptación en NY)] de las presentaciones recientes. Una sola descarga por empresa."""
    if sym not in SEC_CACHE:
        ua = {'User-Agent': contacto_sec(), 'Accept-Encoding': 'gzip'}
        req = urllib.request.Request(f'https://data.sec.gov/submissions/CIK{CIK[sym]:010d}.json', headers=ua)
        with urllib.request.urlopen(req, timeout=10) as resp:
            crudo = resp.read()
        f = json.loads(gzip.decompress(crudo) if crudo[:2] == b'\x1f\x8b' else crudo)['filings']['recent']
        SEC_CACHE[sym] = [(a, b or '', dt.datetime.fromisoformat(c.replace('Z', '+00:00')).astimezone(NY))
                          for a, b, c in zip(f['form'], f['items'], f['acceptanceDateTime'])]
        time.sleep(0.15)                                                              # la SEC permite hasta 10 consultas por segundo
    return SEC_CACHE[sym]


def es_reporte_sec(sym, forma, puntos, t):
    """¿Esa presentación es el reporte trimestral?"""
    if sym == 'ASML':                                # extranjera: usa 6-K sin puntos; reporta a las ~6:00 NY a mitad de ene/abr/jul/oct
        return forma == '6-K' and t.month in (1, 4, 7, 10) and 12 <= t.day <= 29 and t.hour < 7
    if forma != '8-K' or '2.02' not in [p.strip() for p in puntos.split(',')]:
        return False
    return not (sym == 'TSLA' and t.month in (1, 4, 7, 10) and t.day <= 5)            # entregas trimestrales de Tesla: mismo punto, no es el reporte


def reportes_sec(fecha):
    contacto_sec()                                        # sin contacto no se consulta a la SEC
    if not SEC_INICIO:
        SEC_INICIO.append(time.monotonic())
    out, fallas = [], []
    for sym in CIK:
        if sym not in SEC_CACHE and sym not in SEC_FALLAS and time.monotonic() - SEC_INICIO[0] > SEC_PLAZO:
            SEC_FALLAS[sym] = f'plazo de {SEC_PLAZO} s agotado'
        if sym in SEC_FALLAS:
            fallas.append(sym); continue
        try:
            filas = sec_presentaciones(sym)
        except Exception as e:
            SEC_FALLAS[sym] = f'{type(e).__name__}: {e}'[:80]; fallas.append(sym)
            if len(SEC_FALLAS) >= 3 and not SEC_CACHE:
                raise RuntimeError(f'la SEC no responde ({SEC_FALLAS[sym]})')         # caída general: no gastar 14 esperas
            continue
        for forma, puntos, t in filas:
            if t.date() != fecha or not es_reporte_sec(sym, forma, puntos, t):
                continue
            hm = t.hour * 60 + t.minute
            hora = 'time-pre-market' if hm < 570 else 'time-after-hours' if hm >= 960 else None
            if hora:                                  # en plena sesión no es un reporte nuevo (Costco 2022: trámite del día siguiente)
                out.append(dict(simbolo=sym, hora=hora, estimado_eps=None, nombre=None, fuente='sec.gov')); break
    if len(fallas) == len(CIK):
        raise RuntimeError(f'la SEC no respondió para ninguna empresa ({next(iter(SEC_FALLAS.values()), "")})')
    return out


def yahoo(sym):
    """Último precio contra el cierre de la sesión anterior (no contra el de hace 5 días)."""
    d = json.loads(bajar(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5d&interval=1d'))
    r = d['chart']['result'][0]; m = r['meta']
    cierres = [x for x in (r.get('indicators', {}).get('quote', [{}])[0].get('close') or []) if x is not None]
    precio = m.get('regularMarketPrice')
    dias = [dt.datetime.fromtimestamp(t, NY).date() for t in (r.get('timestamp') or [])][:len(cierres)]
    hoy = dt.datetime.now(NY).date()
    prev = None
    if cierres:                                   # si la última vela es de hoy, el cierre anterior es la penúltima
        prev = cierres[-2] if (dias and dias[-1] >= hoy and len(cierres) > 1) else cierres[-1]
    return dict(precio=precio, cierre_anterior=prev, cambio=(precio / prev - 1) if (precio is not None and prev) else None)


def titulares(n=8):
    raiz = ET.fromstring(bajar('https://www.cnbc.com/id/100003114/device/rss/rss.html'))
    return [i.findtext('title') for i in raiz.iter('item')][:n]


PALABRAS_MERCADO = re.compile(r'\b(?:tariffs?|arancel(?:es)?|china|fed|powell|rates?|interest|markets?|stocks?|trade deal|deals?|sanctions?|nvidia|apple|chips?|semiconductors?|tax(?:es)?|dollar|oil|war|iran|russia)\b', re.I)


def trump(n=20):
    """Últimos posts de Trump en Truth Social (archivo público trumpstruth.org; si falla, la API de Truth Social)."""
    try:
        raiz = ET.fromstring(bajar('https://trumpstruth.org/feed'))
        posts = [dict(hora=i.findtext('pubDate'), texto=re.sub(r'<[^>]+>', ' ', i.findtext('description') or i.findtext('title') or '').strip()[:400],
                      enlace=i.findtext('link')) for i in raiz.iter('item')][:n]
    except Exception:
        datos = json.loads(bajar('https://truthsocial.com/api/v1/accounts/107780257626128497/statuses?limit=20&exclude_replies=true'))
        posts = [dict(hora=x.get('created_at'), texto=re.sub(r'<[^>]+>', ' ', x.get('content') or '').strip()[:400], enlace=x.get('url')) for x in datos][:n]
    for p in posts:
        p['habla_de_mercado'] = bool(PALABRAS_MERCADO.search(p['texto']))
    return posts


def dealers():
    """DIX (compra en dark pools) y GEX (gamma de los dealers) de SqueezeMetrics: último día y su percentil en 1 año."""
    filas = bajar('https://squeezemetrics.com/monitor/static/DIX.csv', 30).decode().strip().splitlines()[1:]
    f = [r.split(',') for r in filas[-250:] if len(r.split(',')) >= 4]
    if not f:
        return None
    dix = [float(r[2]) for r in f]; gex = [float(r[3]) for r in f]
    pct = lambda xs: round(sum(x <= xs[-1] for x in xs) / len(xs), 2)
    return dict(fecha=f[-1][0], dix=round(dix[-1], 4), dix_pct=pct(dix), gex=round(gex[-1] / 1e9, 2), gex_pct=pct(gex))


def fondos(hoy):
    """COT de la CFTC (Nasdaq-100 consolidado): posición neta de los fondos apalancados / interés abierto y su cambio en la semana.
    Laboratorio 8 años: si recortan fuerte (cambio < -2.6 pp) nuestras estrategias ganan mucho menos esa semana (t≈2.5). En sombra."""
    import io, csv, zipfile
    filas = []
    for y in (hoy.year - 1, hoy.year):
        try:
            z = zipfile.ZipFile(io.BytesIO(bajar(f'https://www.cftc.gov/files/dea/history/fut_fin_txt_{y}.zip', 60)))
            filas += [r for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding='latin-1'))
                      if 'NASDAQ-100 Consolidated' in r['Market_and_Exchange_Names']]
        except Exception:
            pass
    filas.sort(key=lambda r: r['Report_Date_as_YYYY-MM-DD'])
    if len(filas) < 2:
        return None
    def neto(r):
        oi = float(r['Open_Interest_All'])
        if oi <= 0:
            raise ValueError('Open_Interest_All <= 0 en COT')
        return (float(r['Lev_Money_Positions_Long_All']) - float(r['Lev_Money_Positions_Short_All'])) / oi
    a, b = filas[-2], filas[-1]; cambio = neto(b) - neto(a)
    return dict(reporte=b['Report_Date_as_YYYY-MM-DD'], neto_apalancados=round(neto(b), 4), cambio_semana=round(cambio, 4),
                lectura='recortaron fuerte' if cambio < -0.0259 else 'aumentaron fuerte' if cambio > 0.0233 else 'normal')


def feriados_bolsa():
    """Feriados de la bolsa de EE. UU. (los mismos FERIADOS de bot_nasdaq.py, leídos como texto: aquí no se importa MetaTrader)."""
    try:
        src = open(os.path.join(HERE, 'bot_nasdaq.py'), encoding='utf-8').read()
        m = re.search(r"FERIADOS\s*=\s*\{([^}]*)\}", src, re.S)
        return set(re.findall(r"'(\d{4}-\d\d-\d\d)'", m.group(1))) if m else set()
    except OSError:
        return set()


def anterior_habil(d, feriados=None):
    """Día hábil de bolsa anterior a d. AUDIT_014 A4: salta también los feriados (el viernes después de Thanksgiving mira
    los reportes del miércoles, no los del jueves feriado)."""
    feriados = feriados_bolsa() if feriados is None else feriados
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5 or str(d) in feriados:
        d -= dt.timedelta(days=1)
    return d


def main():
    ahora = dt.datetime.now(NY); hoy = ahora.date(); ayer = anterior_habil(hoy)
    REPORTES_FILAS.clear(); FUENTE_REPORTES.clear(); FALLO_NASDAQ.clear(); SEC_CACHE.clear(); SEC_FALLAS.clear(); SEC_INICIO.clear()
    c = dict(fecha=str(hoy), generado_ny=ahora.strftime('%Y-%m-%d %H:%M'), errores={})
    for clave, fn in [('calendario', lambda: calendario(hoy)), ('reportes_ayer', lambda: reportes(ayer)),
                      ('reportes_hoy', lambda: reportes(hoy)), ('titulares', titulares), ('trump', trump),
                      ('nasdaq_futuro', lambda: yahoo('NQ=F')), ('sp_futuro', lambda: yahoo('ES=F')), ('vix', lambda: yahoo('%5EVIX')), ('vix9d', lambda: yahoo('%5EVIX9D')), ('dealers', dealers), ('fondos', lambda: fondos(hoy))]:
        try:
            c[clave] = fn()
        except Exception as e:
            c[clave] = None; c['errores'][clave] = f'{type(e).__name__}: {e}'[:200]
    c['reportes_filas'] = dict(REPORTES_FILAS); c['reportes_fuente'] = dict(FUENTE_REPORTES)
    if FALLO_NASDAQ:
        c['reportes_nasdaq_fallo'] = FALLO_NASDAQ[0]                 # informativo: si la SEC respondió, el contexto está completo
    if SEC_FALLAS and 'sec.gov' in FUENTE_REPORTES.values():
        c['errores']['reportes'] = f'la SEC no respondió para {", ".join(sorted(SEC_FALLAS))}: no se sabe si reportaron'
    if REPORTES_FILAS and not any(REPORTES_FILAS.values()):     # ni ayer ni hoy hay empresas: la fuente probablemente falló
        c['errores']['reportes'] = f'nasdaq.com devolvió 0 empresas para {sorted(REPORTES_FILAS)}: no se pudo ver si reporta algún gigante'
    eventos = ' | '.join(e['evento'] or '' for e in (c.get('calendario') or []))
    c['marcas'] = dict(
        decision_fed=bool(re.search(r'Federal Funds Rate|FOMC Statement', eventos, re.I)),
        minutas_fed=bool(re.search(r'FOMC Meeting Minutes', eventos, re.I)),
        cpi=bool(re.search(r'\bCPI\b', eventos)),
        empleo_nfp=bool(re.search(r'Non-Farm|Nonfarm', eventos, re.I)),
        pce=bool(re.search(r'\bPCE\b', eventos)),
        gigantes_reportaron_ayer_tras_cierre=[r['simbolo'] for r in (c.get('reportes_ayer') or []) if 'after' in (r.get('hora') or '').lower()],
        gigantes_reportan_hoy_antes=[r['simbolo'] for r in (c.get('reportes_hoy') or []) if 'pre' in (r.get('hora') or '').lower()],
        gigantes_reportan_hoy_tras_cierre=[r['simbolo'] for r in (c.get('reportes_hoy') or []) if 'after' in (r.get('hora') or '').lower()],
        gap_nasdaq_futuro=(c.get('nasdaq_futuro') or {}).get('cambio'),
        vix=(c.get('vix') or {}).get('precio'),
        vix9d_vix=round(c['vix9d']['cierre_anterior'] / c['vix']['cierre_anterior'], 3) if (c.get('vix9d') or {}).get('cierre_anterior') and (c.get('vix') or {}).get('cierre_anterior') else None,
        dix_pct=(c.get('dealers') or {}).get('dix_pct'), gex_pct=(c.get('dealers') or {}).get('gex_pct'),
        fondos_semana=(c.get('fondos') or {}).get('lectura'),
        trump_posts_de_mercado=sum(1 for p in (c.get('trump') or []) if p.get('habla_de_mercado')))
    os.makedirs(os.path.join(HERE, 'contexto'), exist_ok=True)
    for nombre in (f'{hoy}.json', 'hoy.json'):
        with open(os.path.join(HERE, 'contexto', nombre), 'w', encoding='utf-8') as fh:
            json.dump(c, fh, ensure_ascii=False, indent=1)
    m = c['marcas']
    print(f"Reportes: fuente {c['reportes_fuente'] or 'ninguna'} · empresas por fecha en nasdaq.com {c.get('reportes_filas')} · errores {c['errores'] or 'ninguno'}")
    print(f"Contexto {hoy}: {len(c.get('calendario') or [])} eventos ({eventos or 'ninguno'}) · decisión Fed {m['decision_fed']} · minutas {m['minutas_fed']} · "
          f"reportaron ayer {m['gigantes_reportaron_ayer_tras_cierre']} · hoy antes {m['gigantes_reportan_hoy_antes']} · hoy después {m['gigantes_reportan_hoy_tras_cierre']} · "
          f"futuro Nasdaq {m['gap_nasdaq_futuro']} · VIX {m['vix']} · VIX9D/VIX {m['vix9d_vix']} · Trump: {len(c.get('trump') or [])} posts ({m['trump_posts_de_mercado']} de mercado) · DIX pct {m['dix_pct']} · GEX pct {m['gex_pct']} · fondos {m['fondos_semana']} · errores {c['errores']}")


if __name__ == '__main__':
    main()
