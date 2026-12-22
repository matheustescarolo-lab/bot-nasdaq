"""Baja UNA VEZ de la SEC las presentaciones 8-K (punto 2.02) y 6-K (ASML) de 2011 a 2026. Datos públicos. El contacto va en SEC_CONTACTO y nunca se imprime."""
import os, json, gzip, time, csv, urllib.request
C = ' '.join((os.environ.get('SEC_CONTACTO') or '').split())
if '@' not in C: raise SystemExit('falta SEC_CONTACTO')
CIK = dict(NVDA=[1045810], MSFT=[789019], AAPL=[320193], AMZN=[1018724], GOOGL=[1652044, 1288776], META=[1326801], AVGO=[1730168, 1649338, 1441634], TSLA=[1318605],
           NFLX=[1065280], COST=[909832], AMD=[2488], PLTR=[1321655], ASML=[937966], ADBE=[796343], INTC=[50863], CSCO=[858877], QCOM=[804328], ORCL=[1341439])
def baja(nombre):
    err = ''
    for k in range(4):
        try:
            r = urllib.request.Request('https://data.sec.gov/submissions/' + nombre, headers={'User-Agent': C, 'Accept-Encoding': 'gzip'})
            x = urllib.request.urlopen(r, timeout=30).read(); time.sleep(0.2)
            return json.loads(gzip.decompress(x) if x[:2] == b'\x1f\x8b' else x)
        except Exception as e:
            err = type(e).__name__; time.sleep(5*(k+1))
    raise SystemExit(f'falló {nombre}: {err}')
F = []
for s, L in CIK.items():
    for c in L:
        d = baja(f'CIK{c:010d}.json'); bl = [d['filings']['recent']] + [baja(x['name']) for x in d['filings'].get('files', []) if x['filingTo'] >= '2011-01-01']
        n = 0
        for b in bl:
            for a, i, t, dia in zip(b['form'], b['items'], b['acceptanceDateTime'], b['filingDate']):
                if dia >= '2011-01-01' and ((a == '8-K' and '2.02' in (i or '')) or (a == '6-K' and s == 'ASML')): F.append((s, c, a, i, t, dia)); n += 1
        print('SEC', s, c, d['name'], n, flush=True)
F = sorted(set(F), key=lambda r: (r[0], r[4]))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reportes_sec.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['simbolo', 'cik', 'forma', 'puntos', 'aceptado_utc', 'fecha_presentacion']); w.writerows(F)
print('SEC total', len(F))
