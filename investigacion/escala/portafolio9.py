"""portafolio9.py = portafolio8.py (congelado, aprobado por Gemini) + Scaling Plan de FTMO (env ESCALA=1). 12-dic-2026.
Scaling Plan (reglas oficiales ftmo.com/es/reward-growth-and-scaling-plan): ≥4 meses (84 días hábiles) desde el fondeo o el último escalado,
≥10% de ganancia neta sobre el capital actual en ese periodo, ≥2 cobros en ese periodo, balance ≥ 0 → +25% del capital inicial
(100K → 125K → 150K…), reparto 90%. Tope $2M sumando todas las cuentas FTMO. El tamaño del bot, los límites (5%/10%) y el margen
escalan con el capital. Si la cuenta se quema, se pierde el escalado. Todo lo demás es idéntico a portafolio8.py.
Uso: FUTS= CFDX=t5,cti ESCALA=1 python3 portafolio9.py <carpeta con rg_base.pkl> 14 realista"""
import sys, os, pickle, numpy as np
CARPETA, PEN, NOMBRE = sys.argv[1], float(sys.argv[2]), sys.argv[3]
os.chdir(CARPETA); sys.path.insert(0, CARPETA)
import reglas as R
Co, Wo, Cr, Wr = pickle.load(open(os.environ.get('RG', 'rg_base.pkl'), 'rb'))
MO, MR = R.pesos(('cot', 'r9', 'nfp', 'pay')); N = len(MO); precio = np.array(R.precio, float)
if os.environ.get('PRECIO_FIJO'): precio = np.full(N, float(os.environ['PRECIO_FIJO']))
RAMPA = np.arange(1, 79)/78; SLIP = 2.0
H = 252*int(os.environ.get('ANIOS', 3)); SIMS = int(os.environ.get('SIMS', 2000))
LIM = float(os.environ.get('LIM', 5000)); TAX = float(os.environ.get('TAX', 0.25)); EXTRA = float(os.environ.get('EXTRA', 0))
CAP, CAP_MIN = 30_000, 15_000
FB = int(os.environ.get('FB', 2)); FUTS = [f for f in os.environ.get('FUTS', 'lucid,fnf,mffu').split(',') if f]; FRENO = os.environ.get('FRENO', '1') == '1'
ESCALA = os.environ.get('ESCALA', '0') == '1'; TAMF = float(os.environ.get('TAMF', 6)); TOPE_FTMO = 2_000_000
BAL0 = float(os.environ.get('BAL0', -698.08))                                # reto actual al 11-dic-2026 (equity $99,301.92)


DAXN = float(os.environ.get('DAXN', 0))                               # AUDIT_001 A2: DAX y Nasdaq sumados vela a vela (rejilla de 2:00 NY, 168 velas)
if DAXN: _dx = np.load(os.environ.get('DAXF', '/tmp/daxc_m15b025_2019.npz')); DC, DW = _dx['c'], _dx['w']
P0 = 90
def camino(k, no, nr, base, dax=True):
    hay = (no > 0 and Co[k, -1] != 0) or (nr > 0 and Cr[k, -1] != 0)
    hay_dx = dax and bool(DAXN) and bool(np.any(DC[k] != 0))
    if not (hay or hay_dx): return None, None
    q = (PEN - EXTRA)*base*RAMPA
    if not hay_dx: return (no*Co[k] + nr*Cr[k] - q, no*Wo[k] + nr*Wr[k] - q) if hay else (None, None)
    c = DAXN*base/6*DC[k]; w = DAXN*base/6*DW[k]
    if hay: c[P0:] += no*Co[k] + nr*Cr[k] - q; w[P0:] += no*Wo[k] + nr*Wr[k] - q
    return c, w


def rampa(n): return RAMPA if n == 78 else np.concatenate([np.zeros(n - 78), RAMPA])


BASE_CFD = dict(dias1=0, net1=0.0, extra=0.0, t2=0.05, dd_d=0.05, trailing=False, dmin=4, buenos=False, ciclo=21, refund=1.0, lev=15, buf=0.0,
                cap=100_000, maxdd=0.10, dd_d1=None, maxdd1=None, cap_dia=None, una_fase=False, frac_pago=1.0, min_pago=0.0)   # 12-dic: reglas por firma
CFDS = {'ftmo': dict(BASE_CFD, t1=0.10, precio=590, split=0.8, tope=1e12, max_n=4),
        'fxify': dict(BASE_CFD, t1=0.10, precio=400, split=0.8, tope=1e12, max_n=int(os.environ.get('FX_N', 4)),
                      dd_d=0.04, trailing=True, dmin=5, lev=10, buf=6000.0),
        't5': dict(BASE_CFD, t1=0.08, precio=545, split=0.8, tope=4000, max_n=1, dmin=3, buenos=True, ciclo=10, refund=0.7),
        'cti': dict(BASE_CFD, t1=0.10, precio=549, split=0.8, tope=1e12, max_n=2, dmin=3, buenos=True, refund=0.0, extra=2.0, lev=10,
                    dias1=7, net1=2000.0),
        'fintokei': dict(BASE_CFD, t1=0.08, t2=0.06, precio=679, split=0.8, tope=1e12, max_n=4, dmin=3, ciclo=10, refund=0.0),
        # 12-dic-2026 (claude/propfirms-bots-dic2026.md): reglas públicas verificadas; lo no publicado, supuesto prudente
        'audacity': dict(BASE_CFD, t1=0.10, t2=0.05, dd_d1=0.075, maxdd1=0.15, precio=549, split=0.75, tope=1e12, max_n=1, ciclo=10, refund=1.0),
        'blueberry': dict(BASE_CFD, t1=0.08, t2=0.06, dd_d=0.04, precio=893, split=0.8, tope=1e12, max_n=1, dmin=3, ciclo=10, refund=0.0, lev=10),
        'e8pro': dict(BASE_CFD, t1=0.08, una_fase=True, dd_d=0.025, maxdd=0.08, cap_dia=0.02, precio=488, split=0.8, tope=1e12, max_n=1, dmin=1,
                      ciclo=1, frac_pago=0.5, min_pago=0.01, refund=0.0),
        'fn25': dict(BASE_CFD, cap=25_000, t1=0.08, t2=0.05, precio=260, split=0.8, tope=1e12, max_n=1, dmin=5, ciclo=10, refund=200/260)}
FTMO_VIVAS = []                                                                  # para el tope de $2M entre cuentas FTMO

class CFD:
    def __init__(s, bal0=0.0, f='ftmo'):
        s.f = f; P = CFDS[f]; s.__dict__.update({k: v for k, v in P.items() if k not in ('precio', 'max_n')})
        s.precio_reto = P['precio']; s.C00 = P['cap']; s.m = 1.0
        s.etapa, s.bal, s.n, s.pausa, s.k, s.reemb = 1, bal0, 0, 0, 0, False; s.best = max(bal0, 0.0); s.lock = False; s.d1 = 0
        s.ven = 0; s.gan = 0.0; s.ncob = 0; s.split0 = s.split
    @property
    def C0(s): return s.C00*(s.m if s.etapa == 3 else 1.0)
    def nuevo(s):
        s.etapa, s.bal, s.n, s.k, s.reemb = 1, 0.0, 0, 0, False; s.best = 0.0; s.lock = False; s.d1 = 0
        s.m = 1.0; s.split = s.split0; s.ven = 0; s.gan = 0.0; s.ncob = 0
    def piso(s):
        if s.lock: return 0.0
        md = s.maxdd1 if (s.etapa == 1 and s.maxdd1) else s.maxdd
        return min(s.best - md*s.C0, 0.0) if s.trailing else -md*s.C0

    def dia(s, k):
        if s.pausa: s.pausa -= 1; return 0.0, False
        C0 = s.C0; listo = False; meta = None; mm = s.m if s.etapa == 3 else 1.0
        mxm = np.floor(0.85*C0*s.lev/(2*precio[k]))
        if s.etapa < 3:
            mf = (s.t1 if s.etapa == 1 else s.t2)*C0; listo = (s.bal >= mf) and not s.buenos
            if s.bal >= mf and s.buenos: meta = 0.0055*C0
            else: meta = None if listo else max(mf - s.bal, 100)
        kx = s.C00/100_000
        if s.cap_dia: meta = s.cap_dia*C0 if meta is None else min(meta, s.cap_dia*C0)
        if listo: no, nr = (kx if MO[k] > 0 else 0), (kx if MR[k] > 0 else 0); base = (no+nr)/2
        elif kx == 1:
            b6 = (TAMF if s.etapa == 3 else 6)*mm; no = int(np.round(b6*MO[k])); nr = int(min(np.round(b6*MR[k]), max(mxm-no, 0))); base = b6
        else:                                                            # cuentas chicas: lotes CFD fraccionarios
            b6 = (TAMF if s.etapa == 3 else 6)*mm*kx; no = b6*MO[k]; nr = min(b6*MR[k], max(mxm-no, 0)); base = b6
        ddd = s.dd_d1 if (s.etapa == 1 and s.dd_d1) else s.dd_d
        room = min(ddd*C0, s.bal - s.piso()); m = no + nr + (DAXN*base/6/40_000 if (DAXN and np.any(DC[k] != 0)) else 0)   # AUDIT_002 A2
        c, w = camino(k, no, nr, base); r, quema, opero = 0.0, False, False
        if c is not None and s.extra: c = c - s.extra*base*rampa(len(c)); w = w - s.extra*base*rampa(len(c))
        fr = room - max(0.004*C0, 60*m)                                  # AUDIT_001 A5: colchón 0.4% del capital actual
        if c is not None and fr > 0:
            opero = True; r = c[-1]
            hit = np.nonzero((w <= -fr) | ((c >= meta) if meta is not None else False))[0]
            if len(hit):
                t = hit[0]
                if w[t] <= -room: r, quema = -room, True
                elif w[t] <= -fr: r = max(-fr - SLIP*2*m, -room)
                else: r = c[t]
        agot = 0.02 if s.etapa < 3 else 0.008
        if quema or s.bal + r - s.piso() < agot*C0: return 0.0, True
        s.bal += r; s.n += (r >= 0.005*C0) if s.buenos else opero; s.best = max(s.best, s.bal)
        if s.trailing and s.best >= s.maxdd*C0: s.lock = True
        if s.etapa < 3:
            if s.bal >= mf and s.n >= s.dmin:
                if s.una_fase: s.etapa = 2
                s.etapa += 1; s.bal = 0.0; s.best = 0.0; s.lock = False; s.n = 0; s.pausa = 2 if s.etapa == 2 else 5; s.k = 0
                if s.etapa == 3: s.ven = 0; s.gan = 0.0; s.ncob = 0
            return 0.0, False
        s.k += 1; s.d1 += r >= 0.005*C0; s.ven += 1; s.gan += r
        primero_ok = s.reemb or (s.d1 >= s.dias1 and s.bal >= s.net1)
        pago = 0.0
        if primero_ok and (s.k >= s.ciclo or (not s.reemb and s.dias1)) and s.bal - s.buf > max(0.0, s.min_pago*C0):
            q = min(s.frac_pago*(s.bal - s.buf), s.tope/s.split); pago = s.split*q + (0 if s.reemb else s.refund*s.precio_reto); s.reemb = True; s.bal -= q; s.k = 0
            s.ncob += 1
            if s.trailing: s.lock = True
        if ESCALA and s.f == 'ftmo' and s.ven >= 84 and s.gan >= 0.10*C0 and s.ncob >= 2 and s.bal >= 0:
            total = sum(a.C00*(a.m if a.etapa == 3 else 1.0) for a in FTMO_VIVAS)
            if total + 0.25*s.C00 <= TOPE_FTMO: s.m += 0.25; s.split = 0.9
            s.ven = 0; s.gan = 0.0; s.ncob = 0
        return pago, False


class Fut:
    def __init__(s, firma):
        s.f = firma; P = FIRMAS[firma]; s.__dict__.update(P); s.nuevo()
    def nuevo(s): s.etapa, s.bal, s.best, s.lock, s.maxd, s.n, s.buenos, s.pagos, s.desde = 1, 0.0, 0.0, False, 0.0, 0, 0, 0, 0.0
    def piso(s): return 100.0 if s.lock else min(s.best - s.mll, 100.0)
    def dia(s, k):
        b = s.be if s.etapa == 1 else s.bf; no = int(np.round(b*MO[k])); nr = int(np.round(b*MR[k])); m = no + nr
        c, w = camino(k, no, nr, b, dax=False)                          # AUDIT_002 A2: las cuentas de futuros no operan el DAX
        if c is None: return 0.0, False
        room = s.bal - s.piso(); fr = min(room, s.dll) if s.dll else room
        if room <= 25*m: s.nuevo(); return 0.0, True
        meta = min(max(s.meta - s.bal, 100), s.meta*s.cons*0.95) if s.etapa == 1 else None
        r = c[-1]; hit = np.nonzero((w <= -fr) | ((c >= meta) if meta is not None else False))[0]
        if len(hit):
            t = hit[0]
            if w[t] <= -room: s.nuevo(); return 0.0, True
            r = (-fr - SLIP*2*m if w[t] <= -fr else c[t] - SLIP*2*m)
            if r <= -room: s.nuevo(); return 0.0, True
        s.bal += r; s.n += 1; s.best = max(s.best, s.bal)
        if s.best >= s.mll + 100: s.lock = True
        if s.etapa == 1:
            s.maxd = max(s.maxd, r)
            if s.bal >= s.meta and s.n >= s.dmin and s.maxd <= s.cons*s.bal:
                s.etapa, s.bal, s.best, s.lock, s.n, s.buenos = 2, 0.0, 0.0, False, 0, 0
            return 0.0, False
        s.buenos += r >= s.bench
        if s.regla == 'buffer':
            if s.bal - 2100 >= 500:
                q = s.bal - 2100; s.bal -= q; s.lock = True; s.pagos += 1
                return s.split*q, False
            return 0.0, False
        if s.buenos >= 5 and s.bal > 0:
            q = min(s.__dict__.get('frac', 0.5)*s.bal, s.tope)
            if q >= s.min_ret:
                s.bal -= q; s.lock = True; s.buenos = 0; s.pagos += 1
                if s.pagos >= s.__dict__.get('max_pagos', 5): s.nuevo(); return s.split*q, True
                return s.split*q, False
        return 0.0, False


_A = dict(be=int(os.environ.get('LE', 3)), bf=int(os.environ.get('LF', 1)))
FIRMAS = {
    'lucid': dict(_A, precio=float(os.environ.get('LUCID_P', 126)), meta=3000, mll=2000, cons=0.5, dmin=2, split=0.9, tope=2000, regla='flex', max_n=5,
                  dll=float(os.environ.get('LUCID_DLL', 0)), bench=150, min_ret=500),   # LucidFlex 50K (12-dic-2026: $126 lista, MLL $2,000 EOD, 50% de la ganancia hasta $2,000 por cobro)
    'fnf':   dict(_A, precio=85, meta=2500, mll=1500, cons=0.4, dmin=3, split=0.95, tope=1500, regla='flex', max_n=5, dll=0, bench=200, min_ret=250),
    'lucid100': dict(_A, precio=215, meta=6000, mll=3000, cons=0.5, dmin=2, split=0.9, tope=2500, regla='flex', max_n=5, dll=0, bench=200, min_ret=500),
    'ftmof': dict(_A, precio=float(os.environ.get('FF_P', 400)), meta=6000, mll=4500, cons=0.5, dmin=1, split=0.9, tope=float(os.environ.get('FF_TOPE', 4000)), regla='flex', max_n=3, dll=1500, bench=200, min_ret=250, max_pagos=999, frac=float(os.environ.get('FF_FRAC', 0.5))),
    'mffu':  dict(_A, precio=159, meta=3000, mll=2000, cons=0.3, dmin=4, split=0.9, tope=1e9, regla='buffer', max_n=3, dll=0, bench=150, min_ret=500),
}
CTI_TARDE = os.environ.get('CTI_TARDE') == '1'
FK_D = int(os.environ.get('FK_D', 63)); FK_C = float(os.environ.get('FK_C', 10_000))
CFD_EXTRA = [f for f in os.environ.get('CFDX', '').split(',') if f]


def ruta(idx, bal0=BAL0):
    cfd = [CFD(bal0, 'ftmo')]; fut = []; cola = [x for x in os.environ.get('INI', '').split(',') if x]
    FTMO_VIVAS.clear(); FTMO_VIVAS.extend(a for a in cfd if a.f == 'ftmo')
    caja = 0.0; caja_min = 0.0; propio = 0.0; ahorro = 0.0; abierto = False; base_p = 0
    g1 = g2 = None; g3 = g4 = g5 = cti2 = False; cum = 0.0; Y = H//252
    an = np.zeros((Y, 6))                                                       # cobros, gastos, P&L propio, capital FTMO, cuentas, cobros FTMO
    def costo(x): return CFDS[x]['precio'] if x in CFDS else FIRMAS[x]['precio']
    def lleno(x): return (sum(a.f == x for a in cfd) if x in CFDS else sum(a.f == x for a in fut)) >= (CFDS[x] if x in CFDS else FIRMAS[x])['max_n']
    prio = {'ftmo': 0, 't5': 1, 'cti': 2, 'audacity': 1, 'blueberry': 3, 'e8pro': 3, 'fn25': 3, 'fintokei': 4, 'fxify': 4}
    for t, k in enumerate(idx):
        y = t // 252; pago = gasto = 0.0
        for a in list(cfd):
            p, q = a.dia(k); pago += p
            if a.f == 'ftmo': an[y, 5] += p
            if q: cfd.remove(a); cola.append(a.f)
            if p and a.f == 'ftmo' and g1 is None: g1 = t
            if p and a.f == 'cti' and not cti2: cti2 = True; cola.append('cti')
        FTMO_VIVAS.clear(); FTMO_VIVAS.extend(a for a in cfd if a.f == 'ftmo')
        for a in list(fut):
            p, q = a.dia(k); pago += p
            if p and a.f == 'lucid' and g2 is None: g2 = t
            if q: fut.remove(a); cola.append(a.f)
        activas = len(cfd) + len(fut)
        gasto += (17/21 if (t >= 100 and (activas or base_p)) else 0) + 50/21*len({a.f for a in fut})
        pago *= 0.99; cum += pago
        neto_pago = (1 - TAX)*pago
        if g1 is not None and t == g1: cola += ['ftmo']*3 + (['lucid'] if 'lucid' in FUTS else [])
        if g2 is not None and t == g2 and 'lucid' in FUTS: cola += ['lucid']*4
        if not g3 and g1 is not None and t - g1 >= 63 and cum >= 10_000:
            g3 = True; cola += sum(([f]*FIRMAS[f]['max_n'] for f in FUTS if f != 'lucid'), []) + sum(([f]*(1 if f == 'cti' else CFDS[f]['max_n']) for f in CFD_EXTRA if f not in ('fintokei',) and not (f == 'cti' and CTI_TARDE)), [])
        if not g4 and g3 and t - g1 >= 126 and cum >= 20_000: g4 = abierto = True; propio, ahorro = ahorro, 0.0
        if ('fintokei' in CFD_EXTRA or CTI_TARDE) and not g5 and g1 is not None and t - g1 >= FK_D and cum >= FK_C: g5 = True; cola += (['fintokei']*4 if 'fintokei' in CFD_EXTRA else []) + (['cti'] if CTI_TARDE and 'cti' in CFD_EXTRA else [])
        cuentas = [a.f for a in cfd] + [a.f for a in fut] + cola
        meta_res = 4*(sum(costo(x) for x in cuentas) or 590)
        a_caja = min(neto_pago, max(meta_res - caja, 0.0)); caja += a_caja - gasto; neto_pago -= a_caja
        if abierto:
            if t % 21 == 0:
                cap = max(propio, 0)
                base_p = int(cap // CAP) if cap >= CAP else (1 if (base_p >= 1 and cap >= CAP_MIN) else 0)
            if base_p:
                no = int(np.round(base_p*MO[k])); nr = int(np.round(base_p*MR[k]))
                c, w = camino(k, no, nr, base_p)
                if c is not None: propio += c[-1]; an[y, 2] += c[-1]
            propio += neto_pago
        else: ahorro += neto_pago
        cola.sort(key=lambda x: prio.get(x, 9)); pend = []
        for x in cola:
            if lleno(x): continue
            falta = costo(x) - caja
            if falta > 0:
                r1 = min(ahorro, falta); ahorro -= r1; caja += r1; falta -= r1
                if falta > 0 and abierto and base_p == 0: r2 = min(max(propio, 0), falta); propio -= r2; caja += r2
            if caja - costo(x) >= -LIM:
                caja -= costo(x); gasto += costo(x)
                (cfd.append(CFD(0.0, x)) if x in CFDS else fut.append(Fut(x)))
            else: pend.append(x)
        cola = pend; caja_min = min(caja_min, caja)
        an[y, 0] += pago; an[y, 1] += gasto
        if t % 252 == 251:
            an[y, 4] = len(cfd) + len(fut); an[y, 3] = sum(a.C0 for a in cfd if a.f == 'ftmo' and a.etapa == 3)
    neto = an[:, 0] - an[:, 1] + an[:, 2]
    return neto, neto - TAX*np.maximum(neto, 0), an, g1, g4, caja_min


def bootstrap(rng, L=25):
    idx = np.empty(H, int); idx[0] = rng.integers(0, N)
    for t in range(1, H): idx[t] = rng.integers(0, N) if rng.random() < 1/L else (idx[t-1] + 1) % N
    return idx


if __name__ == '__main__':
    rng = np.random.default_rng(42)
    res = [ruta(bootstrap(rng)) for _ in range(SIMS)]
    NE = np.array([r[0] for r in res]); NT = np.array([r[1] for r in res]); AN = np.array([r[2] for r in res]); CM = np.array([r[5] for r in res])
    print(f"== {NOMBRE} · ESCALA={int(ESCALA)} · pen ${PEN} · {SIMS} rutas · {H//252} años")
    for y in range(H//252):
        v = NE[:, y]
        print(f"{2027+y}: mediana ${np.median(v):>9,.0f} · p10 ${np.percentile(v,10):>8,.0f} · p90 ${np.percentile(v,90):>9,.0f} · ≥$200k {np.mean(v>=200_000):4.0%} · ≥$100k {np.mean(v>=100_000):4.0%} | "
              f"cobros FTMO ${np.median(AN[:,y,5]):,.0f} · propio ${np.median(AN[:,y,2]):,.0f} · capital FTMO fondeado al cierre: mediana ${np.median(AN[:,y,3]):,.0f} p90 ${np.percentile(AN[:,y,3],90):,.0f}")
    if os.environ.get('TABLA'):
        G = AN[:, :, 1]; acum = NE.cumsum(1)
        for y in range(H//252):
            print(f"TABLA|{2027+y}|{np.median(G[:,y]):.0f}|{np.median(NE[:,y]):.0f}|{np.mean(NE[:,y]>0):.3f}|{np.mean(NE[:,y]>=50_000):.3f}|{np.median(acum[:,y]):.0f}|{np.mean(acum[:,y]>0):.3f}|{np.percentile(NE[:,y],25):.0f}|{np.percentile(NE[:,y],75):.0f}")
        print(f"BOLSILLO|{-np.median(CM):.0f}|{-np.percentile(CM,90):.0f}|{-CM.min():.0f}")
    v1 = NE[:, 0]
    print(f"AÑO 1: media ${v1.mean():,.0f} · ≥$50k {np.mean(v1>=50_000):.0%} · ≥$25k {np.mean(v1>=25_000):.0%} · <0 {np.mean(v1<0):.0%} · p25 ${np.percentile(v1,25):,.0f} · p75 ${np.percentile(v1,75):,.0f}")
    if H//252 > 1: v2 = NE[:, :2].sum(1); print(f"AÑOS 1+2: mediana ${np.median(v2):,.0f} · ≥$100k {np.mean(v2>=100_000):.0%}")
    tot = NE.sum(1)
    print(f"total: mediana ${np.median(tot):,.0f} · p10 ${np.percentile(tot,10):,.0f} · p90 ${np.percentile(tot,90):,.0f} · pierde {np.mean(tot<0):.0%} · bolsillo máx mediana ${-np.median(CM):,.0f} peor ${-CM.min():,.0f}")
