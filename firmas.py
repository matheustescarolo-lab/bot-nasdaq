"""Reglas de cada prop firm para el bot (rama multifirma, 12-dic-2026). Fuente: claude/propfirms-bots-dic2026.md
(páginas y centros de ayuda de cada firma; lo marcado «confirmar» se pregunta por escrito antes de comprar).

Cada cuenta del bot se llama <firma><número>: ftmo, ftmo2, audacity1, the5ers1, cti1, cti2, blueberry1, e8pro1, fn1…
Índice de fase: 0 = fase 1, 1 = fase 2, 2 = fondeada. Todos los límites son fracción del capital inicial de la cuenta.
- metas: meta de fase 1 y de fase 2 (None = la firma tiene una sola fase).
- diaria / maxima: pérdida diaria y máxima (fijas, sobre el capital inicial) por fase.
- dias_min: días mínimos por fase; dia_rentable: si no es None, solo cuenta el día que gana al menos eso (The5ers, CTI: 0.5%).
- tope_dia: ganancia máxima por día (E8 Pro 2%): al llegar, cierra todo y para hasta mañana.
- noticias: 'ftmo' (Estándar fondeada: cierra 13:50 los días de Fed) · 'alto_impacto_2min' (ninguna orden ±2 min de cada
  noticia de alto impacto, en todas las fases; The5ers High Stakes) · None.
- sin_pendientes: la firma prohíbe el «bracketing» (CTI): el ORB entra a mercado al romper, nunca deja dos órdenes stop.
- solo_fuera_us: no se entra a MetaTrader desde IP de EE. UU. (FTMO).
- instalador: MetaTrader 5 de la firma; None = el genérico de MetaQuotes (vale para cualquier servidor)."""
import re

MT5_GENERICO = 'https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe'

PERFILES = {
    'ftmo': dict(nombre='FTMO 2-Step', metas=(0.10, 0.05), diaria=(0.05, 0.05, 0.05), maxima=(0.10, 0.10, 0.10),
                 dias_min=(4, 4), dia_rentable=None, tope_dia=None, noticias='ftmo', sin_pendientes=False, solo_fuera_us=True,
                 instalador='https://download.terminal.free/cdn/web/ftmo.global.markets/mt5/ftmo5setup.exe'),
    'audacity': dict(nombre='Audacity Ability Challenge', metas=(0.10, 0.05), diaria=(0.075, 0.05, 0.05), maxima=(0.15, 0.10, 0.10),
                     dias_min=(4, 4), dia_rentable=None, tope_dia=None, noticias=None, sin_pendientes=False, solo_fuera_us=False,
                     instalador=None),
    'the5ers': dict(nombre='The5ers High Stakes', metas=(0.08, 0.05), diaria=(0.05, 0.05, 0.05), maxima=(0.10, 0.10, 0.10),
                    dias_min=(3, 3), dia_rentable=0.005, tope_dia=None, noticias='alto_impacto_2min', sin_pendientes=False,
                    solo_fuera_us=False, instalador=None),
    'cti': dict(nombre='CTI 2-Step', metas=(0.10, 0.05), diaria=(0.05, 0.05, 0.05), maxima=(0.10, 0.10, 0.10),
                dias_min=(3, 3), dia_rentable=0.005, tope_dia=None, noticias=None, sin_pendientes=True, solo_fuera_us=False,
                instalador=None),
    'blueberry': dict(nombre='Blueberry Prime', metas=(0.08, 0.06), diaria=(0.04, 0.04, 0.04), maxima=(0.10, 0.10, 0.10),
                      dias_min=(3, 3), dia_rentable=None, tope_dia=None, noticias=None, sin_pendientes=False, solo_fuera_us=False,
                      instalador=None),
    'e8pro': dict(nombre='E8 Pro', metas=(0.08, None), diaria=(0.025, 0.025, 0.025), maxima=(0.08, 0.08, 0.08),
                  dias_min=(1, 0), dia_rentable=None, tope_dia=0.02, noticias=None, sin_pendientes=False, solo_fuera_us=False,
                  instalador=None),
    'fn': dict(nombre='FundedNext Stellar 2-Step', metas=(0.08, 0.05), diaria=(0.05, 0.05, 0.05), maxima=(0.10, 0.10, 0.10),
               dias_min=(5, 5), dia_rentable=None, tope_dia=None, noticias=None, sin_pendientes=False, solo_fuera_us=False,
               instalador=None),
}


def firma_de(cuenta):
    """'ftmo' → 'ftmo', 'ftmo3' → 'ftmo', 'cti2' → 'cti'. None si no es una cuenta de prop firm (p. ej. 'tickmill')."""
    m = re.fullmatch(r'([a-z0-9]*?[a-z])(\d*)', (cuenta or '').strip().lower())
    if not m:
        return None
    base = m.group(1)
    return base if base in PERFILES else None


def perfil(cuenta):
    """Reglas de la firma de la cuenta; la demo de Tickmill sigue las reglas de FTMO (ensayo)."""
    return PERFILES[firma_de(cuenta) or 'ftmo']


def fase_idx(fase, etapa):
    return 2 if etapa == 'fondeada' else (0 if fase == 1 else 1)


def meta_fase(p, fase):
    """Meta de la fase (fracción) o None si la firma no tiene esa fase."""
    return p['metas'][0 if fase == 1 else 1]


def dias_min_fase(p, fase):
    return p['dias_min'][0 if fase == 1 else 1]


def una_fase(p):
    return p['metas'][1] is None
