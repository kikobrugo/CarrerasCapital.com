"""Obligaciones negociables y bonos provinciales en dólares (lista ARG CORPS de bondterminal.com).

Condiciones de emisión: fichas técnicas de BYMA (open.bymadata.com.ar). La TIR es semestral (S.A.)
y a la peor fecha (YTW): vencimiento o cada rescate anticipado (call) con su precio.
"""
from datetime import date


# Calificación: promedio de agencias según bondterminal.com (17-dic-2026).
# Cada bono: cupón anual %, meses de pago (mes, día), vencimiento, amortizaciones [(fecha, % del original)],
# llamadas [(desde, precio)], residual inicial (% del original vigente antes de los pagos futuros),
# y cupones escalonados opcionales.
CORP = [
    # ticker, nombre, emisor, tipo
    dict(t="MGCM", calif="B", nombre="Pampa 7,95% 2031", tipo="corp", cupon=7.95, mes=(3, 9), dia=10,
         vto=date(2031, 9, 10), amort=[(date(2031, 9, 10), 100)],
         calls=[(date(2027, 9, 10), 103.975), (date(2028, 9, 10), 101.9875), (date(2029, 9, 10), 100)]),
    dict(t="PNXC", calif="BB−", nombre="Pan American 8,5% 2032", tipo="corp", cupon=8.5, mes=(4, 10), dia=30,
         vto=date(2032, 4, 30),
         amort=[(date(2030, 4, 30), 33.33), (date(2031, 4, 30), 33.33), (date(2032, 4, 30), 33.34)],
         calls=[(date(2032, 1, 30), 100)]),
    dict(t="TSC3", calif="B", nombre="TGS 8,5% 2031", tipo="corp", cupon=8.5, mes=(1, 7), dia=24,
         vto=date(2031, 7, 24), amort=[(date(2031, 7, 24), 100)],
         calls=[(date(2027, 7, 24), 104.25), (date(2028, 7, 24), 102.125), (date(2029, 7, 24), 100)]),
    dict(t="TTCD", calif="BB−", nombre="Tecpetrol 7,625% 2030", tipo="corp", cupon=7.625, mes=(5, 11), dia=3,
         vto=date(2030, 11, 3), amort=[(date(2030, 11, 3), 100)], calls=[]),
    dict(t="PLC5", calif="BB−", nombre="Pluspetrol 8,125% 2031", tipo="corp", cupon=8.125, mes=(5, 11), dia=18,
         vto=date(2031, 5, 18), amort=[(date(2031, 5, 18), 100)], calls=[]),
    dict(t="YFCJ", calif="B", nombre="YPF Luz 7,875% 2032", tipo="corp", cupon=7.875, mes=(4, 10), dia=16,
         vto=date(2032, 10, 16),
         amort=[(date(2030, 10, 16), 33), (date(2031, 10, 16), 33), (date(2032, 10, 16), 34)], calls=[]),
    dict(t="VSCV", calif="B+", nombre="Vista 8,5% 2033", tipo="corp", cupon=8.5, mes=(6, 12), dia=10,
         vto=date(2033, 6, 10),
         amort=[(date(2031, 6, 10), 33), (date(2032, 6, 10), 33), (date(2033, 6, 10), 34)], calls=[]),
    dict(t="YM34", calif="B", nombre="YPF 8,25% 2034", tipo="corp", cupon=8.25, mes=(1, 7), dia=17,
         vto=date(2034, 1, 17),
         amort=[(date(2032, 1, 17), 30), (date(2033, 1, 17), 30), (date(2034, 1, 17), 40)], calls=[]),
    dict(t="AERD", calif="B", nombre="Aeropuertos 8% 2036", tipo="corp", cupon=8.0, freq=3, dia=5,
         vto=date(2036, 11, 5),
         amort=[(date(2032 + i // 4, [2, 5, 8, 11][i % 4], 5), 5) for i in range(20)], calls=[]),
    dict(t="TLCM", calif="B", nombre="Telecom 9,5% 2031", tipo="corp", cupon=9.5, mes=(1, 7), dia=18,
         vto=date(2031, 7, 18),
         amort=[(date(2029, 7, 18), 33), (date(2030, 7, 18), 33), (date(2031, 7, 18), 34)],
         calls=[(date(2027, 7, 18), 104.75), (date(2028, 7, 18), 102.375), (date(2029, 7, 18), 100)]),
    dict(t="DNCA", calif="B−", nombre="Edenor 9,5% 2033", tipo="corp", cupon=9.5, mes=(4, 10), dia=28,
         vto=date(2033, 4, 28),
         amort=[(date(2031, 4, 28), 33.33), (date(2032, 4, 28), 33.33), (date(2033, 4, 28), 33.34)], calls=[]),
    # Provincias
    dict(t="BC33", calif="B−", nombre="CABA 7,8% 2033", tipo="prov", cupon=7.8, mes=(5, 11), dia=26,
         vto=date(2033, 11, 26),
         amort=[(date(2031, 11, 26), 33.33), (date(2032, 11, 26), 33.33), (date(2033, 11, 26), 33.34)], calls=[]),
    dict(t="NDG4", calif="B−", nombre="Neuquén 7,35% 2034", tipo="prov", cupon=7.35, mes=(2, 8), dia=25,
         vto=date(2034, 8, 25), devenga=date(2026, 7, 30),
         amort=[(date(2032, 8, 25), 33), (date(2033, 8, 25), 33), (date(2034, 8, 25), 34)], calls=[]),
    dict(t="SFD4", calif="B−", nombre="Santa Fe 8,1% 2034", tipo="prov", cupon=8.1, mes=(6, 12), dia=11,
         vto=date(2034, 12, 11),
         amort=[(date(2031 + i, 12, 11), 25) for i in range(4)], calls=[]),
    dict(t="PM29", calif="B−", nombre="Mendoza 5,75% 2029", tipo="prov", cupon=5.75, mes=(3, 9), dia=19,
         vto=date(2029, 3, 19),
         amort=[(date(2023 + i // 2, 3 if i % 2 == 0 else 9, 19), 100 / 13) for i in range(13)], calls=[]),
    dict(t="CO32", calif="B−", nombre="Córdoba 9,75% 2032", tipo="prov", cupon=9.75, mes=(1, 7), dia=2,
         vto=date(2032, 7, 2),
         amort=[(date(2030, 7, 2), 33), (date(2031, 7, 2), 33), (date(2032, 7, 2), 34)], calls=[]),
    dict(t="BA7D", calif="CCC", nombre="Buenos Aires 6,625% 2037", tipo="prov", cupon=6.625, mes=(3, 9), dia=1,
         vto=date(2037, 9, 1),
         amort=[(date(y, m, 1), p) for y, p in [(2024, 1.83), (2025, 2.25), (2026, 2.90), (2027, 3.28),
                                                 (2028, 3.47), (2029, 3.79), (2030, 3.08), (2031, 3.59),
                                                 (2032, 3.77), (2033, 3.94), (2034, 4.20), (2035, 4.40),
                                                 (2036, 4.67), (2037, 4.83)] for m in (3, 9)], calls=[]),
]


def d360(a, b):
    d1 = min(a.day, 30)
    d2 = 30 if (b.day == 31 and d1 == 30) else b.day
    return (b.year - a.year) * 360 + (b.month - a.month) * 30 + (d2 - d1)

def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return date(d.year + y, mo + 1, d.day)

def analizar(b, liq, dirty=None, clean=None):
    fm = b.get("freq", 6); per = 12 // fm; tasa = b["cupon"] / 100
    fechas = [b["vto"]]
    while fechas[-1] > liq:
        fechas.append(add_months(fechas[-1], -fm))
    fechas.sort()
    prev, nxt = fechas[0], fechas[1:]
    amort = {}
    for f, p in b["amort"]:
        amort[f] = amort.get(f, 0) + p
    resid = 100.0 - sum(p for f, p in b["amort"] if f <= liq)
    inicio = max(prev, b.get("devenga", prev))
    accr = resid * tasa * d360(inicio, liq) / 360
    if dirty is None:
        dirty = clean + accr
    frac = d360(liq, nxt[0]) / (360 / per)
    # flujos al vencimiento: (n periodos, cupón, amortización, residual antes del pago, fecha)
    flows = []; r = resid
    for k, f in enumerate(nxt):
        ini = inicio if k == 0 else nxt[k - 1]
        a = amort.get(f, 0.0)
        flows.append((frac + k, r * tasa * d360(ini, f) / 360, a, f))
        r -= a

    def y_de(fl):
        lo, hi = -0.9, 3.0
        for _ in range(100):
            m = (lo + hi) / 2
            pv = sum(cf / (1 + m / 2) ** (n * 2 / per) for n, cf in fl)
            lo, hi = (m, hi) if pv > dirty else (lo, m)
        return m

    caminos = [(None, [(n, c + a) for n, c, a, f in flows])]
    for cd, cp in b.get("calls", []):
        if cd <= liq or cd >= b["vto"]:
            continue
        fl = []; r = resid; ult_n, ult_f = 0.0, inicio
        for n, c, a, f in flows:
            if f < cd:
                fl.append((n, c + a)); r -= a; ult_n, ult_f = n, f
            else:
                break
        dd = d360(ult_f, cd)
        n_cd = (ult_n + dd / (360 / per)) if fl else d360(liq, cd) / (360 / per)
        fl.append((n_cd, r * cp / 100 + r * tasa * dd / 360))
        caminos.append((cd, fl))
    res = [(y_de(fl), cd, fl) for cd, fl in caminos]
    ytm = res[0][0]
    ytw, call, fl = min(res, key=lambda x: x[0])
    pv = sum(cf / (1 + ytw / 2) ** (n * 2 / per) for n, cf in fl)
    mac = sum(n / per * cf / (1 + ytw / 2) ** (n * 2 / per) for n, cf in fl) / pv
    return dict(precio_limpio=round(dirty - accr, 2), corrido=round(accr, 3), tir_pct=round(ytm * 100, 2),
                ytw_pct=round(ytw * 100, 2), call=call.isoformat() if call else None,
                duration=round(mac / (1 + ytw / 2), 2), residual=round(resid, 2),
                paridad_pct=round(dirty / (resid + accr) * 100, 1))


def flujos(b, liq):
    """Pagos futuros cada 100 nominales originales: [(fecha, cupón, amortización)]."""
    fm = b.get("freq", 6); tasa = b["cupon"] / 100
    fechas = [b["vto"]]
    while fechas[-1] > liq:
        fechas.append(add_months(fechas[-1], -fm))
    fechas.sort()
    prev, nxt = fechas[0], fechas[1:]
    amort = {}
    for f, p in b["amort"]:
        amort[f] = amort.get(f, 0) + p
    r = 100.0 - sum(p for f, p in b["amort"] if f <= liq)
    inicio = max(prev, b.get("devenga", prev))
    out = []
    for k, f in enumerate(nxt):
        ini = inicio if k == 0 else nxt[k - 1]
        a = amort.get(f, 0.0)
        out.append((f, r * tasa * d360(ini, f) / 360, a))
        r -= a
    return out
