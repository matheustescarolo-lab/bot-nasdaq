"""DIAGNÓSTICO TEMPORAL (rama fuente-sec, no opera): por qué la SEC responde 403 desde GitHub. Se revierte en el commit siguiente."""
import gzip, urllib.request, urllib.error, re, os, json, time
_t = lambda b: (gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b).decode('utf-8', 'replace')
CONT = 'matheustescarolo-lab@users.noreply.github.com'
for nombre, url, h in [
    ('actual', 'https://data.sec.gov/submissions/CIK0001045810.json', {'User-Agent': f'bot-nasdaq {CONT}', 'Accept-Encoding': 'gzip'}),
    ('formato SEC', 'https://data.sec.gov/submissions/CIK0001045810.json', {'User-Agent': f'Matheus Tescarolo {CONT}', 'Accept-Encoding': 'gzip, deflate', 'Host': 'data.sec.gov'}),
    ('www.sec.gov', 'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001045810&type=8-K&count=10&output=atom', {'User-Agent': f'Matheus Tescarolo {CONT}', 'Accept-Encoding': 'gzip, deflate', 'Host': 'www.sec.gov'})]:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=15) as r: print('DIAG', nombre, r.status, len(r.read()))
    except urllib.error.HTTPError as e: print('DIAG', nombre, e.code, e.headers.get('Server'), re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', _t(e.read())))[:700])
    except Exception as e: print('DIAG', nombre, type(e).__name__, e)
    time.sleep(1)
os.makedirs('contexto', exist_ok=True); json.dump({}, open('contexto/hoy.json', 'w'))
