"""Descarga cotizaciones públicas y arma los archivos del tablero de mercado argentino.

Fuentes: dolarapi.com, api.argentinadatos.com, data912.com, api.coingecko.com.
Uso: python3 scripts/actualizar_datos.py [carpeta_salida]  (por defecto: data)
"""
import json
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

OUT = sys.argv[1] if len(sys.argv) > 1 else "data"
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "tablero-mercado/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def save(name, rows, source):
    with open(f"{OUT}/{name}.json", "w", encoding="utf-8") as f:
        json.dump({"rows": rows, "fuente": source, "descargado": NOW}, f, ensure_ascii=False)
    print(name, len(rows))


# --- Dólar hoy ---
NOMBRES = {"oficial": "Oficial", "blue": "Blue", "bolsa": "MEP", "contadoconliqui": "CCL",
           "mayorista": "Mayorista", "cripto": "Cripto", "tarjeta": "Tarjeta"}
dolares = get("https://dolarapi.com/v1/dolares")
save("dolar_hoy", [
    {"casa": d["casa"], "nombre": NOMBRES.get(d["casa"], d["nombre"]), "compra": d["compra"],
     "venta": d["venta"], "actualizado": d["fechaActualizacion"]}
    for d in dolares
], "https://dolarapi.com/v1/dolares")

# --- Dólar histórico (último año, venta) ---
desde = (date.today() - timedelta(days=365)).isoformat()
hist = {}
for casa, col in [("oficial", "oficial"), ("blue", "blue"), ("bolsa", "mep"), ("contadoconliqui", "ccl")]:
    for r in get(f"https://api.argentinadatos.com/v1/cotizaciones/dolares/{casa}"):
        if r["fecha"] >= desde:
            hist.setdefault(r["fecha"], {"fecha": r["fecha"]})[col] = r["venta"]
save("dolar_hist", [hist[k] for k in sorted(hist)],
     "https://api.argentinadatos.com/v1/cotizaciones/dolares/{oficial,blue,bolsa,contadoconliqui}")

# --- Riesgo país (último año) ---
rp = [r for r in get("https://api.argentinadatos.com/v1/finanzas/indices/riesgo-pais") if r["fecha"] >= desde]
save("riesgo_pais", [{"fecha": r["fecha"], "puntos": r["valor"]} for r in rp],
     "https://api.argentinadatos.com/v1/finanzas/indices/riesgo-pais")


def panel(url, tickers, extra=None):
    data = {x["symbol"]: x for x in get(url)}
    rows = []
    for t in tickers:
        x = data.get(t)
        if not x or not x.get("c"):
            continue
        row = {"ticker": t, "precio": x["c"], "var_pct": x["pct_change"]}
        if extra:
            row.update(extra.get(t, {}))
        rows.append(row)
    return rows


# --- Acciones panel líder (ARS) ---
LIDER = {
    "ALUA": "Aluar", "BBAR": "BBVA Argentina", "BMA": "Banco Macro", "BYMA": "BYMA",
    "CEPU": "Central Puerto", "COME": "Soc. Comercial del Plata", "CRES": "Cresud",
    "CVH": "Cablevisión Holding", "EDN": "Edenor", "GGAL": "Grupo Galicia", "IRSA": "IRSA",
    "LOMA": "Loma Negra", "METR": "Metrogas", "PAMP": "Pampa Energía", "SUPV": "Supervielle",
    "TECO2": "Telecom", "TGNO4": "TGN", "TGSU2": "TGS", "TRAN": "Transener",
    "TXAR": "Ternium Argentina", "VALO": "Grupo Valores", "YPFD": "YPF",
}
save("acciones", panel("https://data912.com/live/arg_stocks", list(LIDER),
                       {k: {"empresa": v} for k, v in LIDER.items()}),
     "https://data912.com/live/arg_stocks")

# --- Bonos soberanos en dólares (especie C, dólar cable: la misma cotización que se usa afuera) ---
BONOS = {
    "AL29C": ("Bonar 2029", "Ley local"), "AL30C": ("Bonar 2030", "Ley local"),
    "AL35C": ("Bonar 2035", "Ley local"), "AE38C": ("Bonar 2038", "Ley local"),
    "AL41C": ("Bonar 2041", "Ley local"), "GD29C": ("Global 2029", "Ley NY"),
    "GD30C": ("Global 2030", "Ley NY"), "GD35C": ("Global 2035", "Ley NY"),
    "GD38C": ("Global 2038", "Ley NY"), "GD41C": ("Global 2041", "Ley NY"),
    "GD46C": ("Global 2046", "Ley NY"),
}
# Condiciones de emisión del canje 2020 (Bonares = Globales): pagos 9/1 y 9/7, base 30/360.
# Cupón: lista de (fecha de pago hasta la que rige, tasa anual %). Amortización: (primera, cuotas, % de cada una).
def semestres(y, m, n):
    out = []
    for _ in range(n):
        out.append(date(y, m, 9))
        y, m = (y, 7) if m == 1 else (y + 1, 1)
    return out


TERMINOS = {
    "29": {"cupon": [(date(2029, 7, 9), 1.0)], "amort": semestres(2025, 1, 10), "cuotas": [10.0] * 10},
    "30": {"cupon": [(date(2021, 7, 9), 0.125), (date(2023, 7, 9), 0.5), (date(2027, 7, 9), 0.75), (date(2030, 7, 9), 1.75)],
           "amort": semestres(2024, 7, 13), "cuotas": [4.0] + [8.0] * 12},
    "35": {"cupon": [(date(2021, 7, 9), 0.125), (date(2022, 7, 9), 1.125), (date(2023, 7, 9), 1.5), (date(2024, 7, 9), 3.625),
                     (date(2027, 7, 9), 4.125), (date(2028, 7, 9), 4.75), (date(2035, 7, 9), 5.0)],
           "amort": semestres(2031, 1, 10), "cuotas": [10.0] * 10},
    "38": {"cupon": [(date(2021, 7, 9), 0.125), (date(2022, 7, 9), 2.0), (date(2023, 7, 9), 3.875), (date(2024, 7, 9), 4.25),
                     (date(2038, 1, 9), 5.0)],
           "amort": semestres(2027, 7, 22), "cuotas": [100 / 22] * 22},
    "41": {"cupon": [(date(2021, 7, 9), 0.125), (date(2022, 7, 9), 2.5), (date(2029, 7, 9), 3.5), (date(2041, 7, 9), 4.875)],
           "amort": semestres(2028, 1, 28), "cuotas": [100 / 28] * 28},
    "46": {"cupon": [(date(2021, 7, 9), 0.125), (date(2022, 7, 9), 1.125), (date(2023, 7, 9), 1.5), (date(2024, 7, 9), 3.625),
                     (date(2027, 7, 9), 4.125), (date(2028, 7, 9), 4.375), (date(2046, 7, 9), 5.0)],
           "amort": semestres(2025, 1, 44), "cuotas": [100 / 44] * 44},
}


def d360(a, b):
    return ((b.year - a.year) * 360 + (b.month - a.month) * 30 + (min(b.day, 30) - min(a.day, 30)))


def analizar(serie, precio, liq):
    """Flujos futuros cada 100 nominales originales, interés corrido, TIR efectiva anual, duration y paridad."""
    t = TERMINOS[serie]
    amort = dict(zip(t["amort"], t["cuotas"]))
    fechas = sorted({d for d in semestres(2021, 1, 52) if d <= t["amort"][-1]})
    residual, prev, flujos, corrido = 100.0, date(2020, 9, 4), [], 0.0
    for d in fechas:
        tasa = next(r for hasta, r in t["cupon"] if d <= hasta)
        dias = 180 if prev != date(2020, 9, 4) else d360(prev, d)
        cupon = residual * tasa / 100 * dias / 360
        am = amort.get(d, 0.0)
        if d > liq:
            if prev <= liq:
                corrido = residual * tasa / 100 * d360(prev, liq) / 360
                residual_hoy = residual
            flujos.append(((d - liq).days / 365, cupon + am))
        residual -= am
        prev = d
    if not flujos:
        return {}
    pv = lambda y: sum(f / (1 + y) ** tt for tt, f in flujos)
    lo, hi = -0.5, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pv(mid) > precio else (lo, mid)
    y = (lo + hi) / 2
    dur = sum(tt * f / (1 + y) ** tt for tt, f in flujos) / pv(y)
    return {"tir_pct": round(y * 100, 2), "tir_sa_pct": round(2 * ((1 + y) ** 0.5 - 1) * 100, 2),
            "precio_limpio": round(precio - corrido, 2), "duration": round(dur, 2),
            "paridad_pct": round(precio / (residual_hoy + corrido) * 100, 1),
            "residual": round(residual_hoy, 2), "vencimiento": t["amort"][-1].isoformat()}


# Liquidación T+1 hábil (sin contar feriados).
liq = date.today() + timedelta(days=1)
while liq.weekday() >= 5:
    liq += timedelta(days=1)
bonos = panel("https://data912.com/live/arg_bonds", list(BONOS),
              {k: {"bono": v[0], "legislacion": v[1]} for k, v in BONOS.items()})
for b in bonos:
    b.update(analizar(b["ticker"][2:4], b["precio"], liq))
    b["liquidacion"] = liq.isoformat()
save("bonos", bonos, "https://data912.com/live/arg_bonds + condiciones de emisión (Ley 27.556 y Decreto 676/2020)")

# --- Obligaciones negociables y provincias en dólares (especie C, como ARG CORPS de bondterminal) ---
sys.path.insert(0, __import__("os").path.dirname(__file__))
import obligaciones  # noqa: E402

cotiz = {x["symbol"]: x for x in get("https://data912.com/live/arg_corp") + get("https://data912.com/live/arg_bonds")}
corp = []
for o in obligaciones.CORP:
    x = cotiz.get(o["t"] + "C")
    if not x or not x.get("c"):
        continue
    fila = {"ticker": o["t"] + "C", "bono": o["nombre"], "tipo": o["tipo"], "calif": o["calif"],
            "precio": x["c"], "var_pct": x["pct_change"], "liquidacion": liq.isoformat()}
    fila.update(obligaciones.analizar(o, liq, dirty=x["c"]))
    corp.append(fila)
save("bonos_corp", corp, "https://data912.com/live/arg_corp + condiciones de emisión (fichas técnicas de BYMA)")

# --- Bonos en pesos: tasa fija (Lecaps y Boncaps) y CER (Boncer) ---
MESES = dict(zip("EFMAYJLGSOND", range(1, 13)))


def vence_codigo(t):
    """Vencimiento a partir del ticker: S29E7 / T30A7 = día + letra de mes + último dígito del año."""
    try:
        dia, mes, anio = int(t[1:3]), MESES[t[3]], 2020 + int(t[4])
        return date(anio, mes, dia).isoformat()
    except (ValueError, KeyError, IndexError):
        return None


PESOS = {
    "S16F7": "Tasa fija", "S26F7": "Tasa fija", "S29E7": "Tasa fija", "S16L7": "Tasa fija",
    "T15E7": "Tasa fija", "T30A7": "Tasa fija", "T31Y7": "Tasa fija", "T30J7": "Tasa fija",
    "TZXM7": "CER", "TZXY7": "CER", "TZX27": "CER", "TZXS7": "CER", "TZXO7": "CER", "TZXD7": "CER",
    "TZX28": "CER", "TX28": "CER", "TX31": "CER",
}
VENCE_CER = {"TZX27": "2027-06-30", "TZX28": "2028-06-30", "TX28": "2028-11-09", "TX31": "2031-11-30"}
MES_CER = {"TZXM7": "2027-03", "TZXY7": "2027-05", "TZXS7": "2027-09", "TZXO7": "2027-10", "TZXD7": "2027-12"}
fuente = {x["symbol"]: x for x in get("https://data912.com/live/arg_notes") + get("https://data912.com/live/arg_bonds")}
pesos = []
for t, tipo in PESOS.items():
    x = fuente.get(t)
    if not x or not x.get("c"):
        continue
    v = vence_codigo(t) if tipo == "Tasa fija" else VENCE_CER.get(t, MES_CER.get(t))
    pesos.append({"ticker": t, "tipo": tipo, "vence": v, "precio": x["c"], "var_pct": x["pct_change"]})
# Pago al vencimiento cada 100 VN (tasa fija), según calculadoras de mercado (lamacro.ar, comparatasas.ar) a dic-2026.
PAGO_FINAL = {"T15E7": 161.10, "S29E7": 111.69, "S16F7": 105.67, "S26F7": 108.37, "T30A7": 157.34,
              "T31Y7": 151.56, "T30J7": 156.04, "S16L7": 120.44}
liq_p = date.today() + timedelta(days=1)
while liq_p.weekday() >= 5:
    liq_p += timedelta(days=1)
for r in pesos:
    pf = PAGO_FINAL.get(r["ticker"])
    if r["tipo"] != "Tasa fija" or not pf or not r["vence"]:
        continue
    dias = (date.fromisoformat(r["vence"]) - liq_p).days
    if dias <= 0:
        continue
    g = pf / r["precio"]
    tea = g ** (365 / dias) - 1
    r.update({"pago_final": pf, "dias": dias, "tna_pct": round((g - 1) * 365 / dias * 100, 2),
              "tea_pct": round(tea * 100, 2), "tem_pct": round(((1 + tea) ** (1 / 12) - 1) * 100, 2)})
pesos.sort(key=lambda r: (r["tipo"] != "Tasa fija", r["vence"] or ""))
save("bonos_pesos", pesos, "https://data912.com/live/arg_notes, https://data912.com/live/arg_bonds")

# --- Wall Street en USD: ADRs argentinos y tecnológicas ---
ADRS = ["YPF", "GGAL", "PAM", "BMA", "CEPU", "TGS", "TEO", "SUPV", "BBAR", "LOMA", "EDN", "CRESY", "IRS"]
USA = ["VIST", "MELI", "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA"]
wall = [dict(r, grupo="ADR argentino") for r in panel("https://data912.com/live/usa_adrs", ADRS)]
wall += [dict(r, grupo="ADR argentino" if r["ticker"] == "VIST" else "EE.UU.")
         for r in panel("https://data912.com/live/usa_stocks", USA)]
save("wall_street", wall, "https://data912.com/live/usa_adrs, https://data912.com/live/usa_stocks")

# --- CEDEARs de ETFs (ARS) ---
# --- CEDEARs de acciones (en pesos) ---
CEDEARS = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "MELI", "KO", "BRKB", "JPM", "WMT",
           "NFLX", "AMD", "XOM", "V", "BABA", "PBR"]
save("cedears_acc", panel("https://data912.com/live/arg_cedears", CEDEARS), "https://data912.com/live/arg_cedears")

ETFS = {
    "SPY": "S&P 500", "QQQ": "Nasdaq 100", "DIA": "Dow Jones", "IWM": "Russell 2000",
    "VEA": "Mercados desarrollados", "EEM": "Mercados emergentes", "EWZ": "Brasil",
    "GLD": "Oro", "XLE": "Energía EE.UU.", "ARKK": "ARK Innovation", "IBIT": "Bitcoin (iShares)",
    "ETHA": "Ethereum (iShares)",
}
save("cedears_etf", panel("https://data912.com/live/arg_cedears", list(ETFS),
                          {k: {"descripcion": v} for k, v in ETFS.items()}),
     "https://data912.com/live/arg_cedears")

# --- Cripto ---
CRIPTO = {"bitcoin": ("BTC", "Bitcoin"), "ethereum": ("ETH", "Ethereum"), "solana": ("SOL", "Solana"),
          "binancecoin": ("BNB", "BNB"), "ripple": ("XRP", "XRP"), "cardano": ("ADA", "Cardano"),
          "tether": ("USDT", "Tether"), "usd-coin": ("USDC", "USD Coin")}
cg = get("https://api.coingecko.com/api/v3/simple/price?ids=" + ",".join(CRIPTO)
         + "&vs_currencies=usd,ars&include_24hr_change=true")
save("cripto", [
    {"ticker": s, "nombre": n, "usd": cg[k]["usd"], "ars": cg[k]["ars"],
     "var_24h_pct": round(cg[k]["usd_24h_change"], 2)}
    for k, (s, n) in CRIPTO.items() if k in cg
], "https://api.coingecko.com/api/v3/simple/price")


# --- Caución bursátil (BYMA Data). Si BYMA rechaza la consulta, se deja el archivo anterior. ---
def caucion():
    req = urllib.request.Request(
        "https://open.bymadata.com.ar/vanoms-be-core/rest/api/bymadata/free/cauciones",
        data=json.dumps({"excludeZeroPxAndQty": True, "T2": False, "T1": False, "T0": True}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "tablero-mercado/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = json.load(r)
    rows = []
    for mon, pref, plazos in [("Pesos", "PESOS", (1, 7, 30)), ("Dólares", "DOLAR", (1, 7))]:
        for p in plazos:
            # El plazo más cercano con operaciones (los vencimientos caen en días hábiles).
            tol = 0 if p == 1 else (3 if p == 7 else 6)
            cands = [x for x in data if x["symbol"].startswith(pref) and abs(x["daysToMaturity"] - p) <= tol
                     and x.get("trade")]
            if not cands:
                continue
            x = min(cands, key=lambda c: (abs(c["daysToMaturity"] - p), -(c.get("volumeAmount") or 0)))
            p_real = x["daysToMaturity"]
            rows.append({"id": f"{'ARS' if pref == 'PESOS' else 'USD'}-{p}", "moneda": mon, "plazo_dias": p_real,
                         "vencimiento": x["maturityDate"], "tna_pct": round(x["trade"] * 100, 2),
                         "tna_promedio_pct": round((x.get("vwap") or 0) * 100, 2),
                         "monto": x.get("volumeAmount"), "hora": x.get("tradeHour")})
    if rows:
        save("caucion", rows, "https://open.bymadata.com.ar (cauciones, contado inmediato)")


try:
    caucion()
except Exception as e:
    print("caucion: sin datos nuevos de BYMA:", e)


# ============ Extras: cada bloque por separado, si uno falla los demás siguen ============
def bloque(nombre, fn):
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        print(f"{nombre}: sin datos nuevos ({e})")


def dias_habiles_antes(d, n):
    while n > 0:
        d -= timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


CCL_HIST = {r["fecha"]: r["ccl"] for r in hist.values() if r.get("ccl")}


def ccl_en(fecha):
    """CCL del día o del último día anterior con dato."""
    for k in range(10):
        f = (date.fromisoformat(fecha) - timedelta(days=k)).isoformat()
        if f in CCL_HIST:
            return CCL_HIST[f]
    return None


# --- Merval (índice MSCI MERVAL de BYMA) en pesos y en dólares CCL, con historia que se va guardando ---
def merval():
    req = urllib.request.Request(
        "https://open.bymadata.com.ar/vanoms-be-core/rest/api/bymadata/free/index-price",
        data=b'{"Content-Type":"application/json"}',
        headers={"Content-Type": "application/json", "User-Agent": "tablero-mercado/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        idx = {x["symbol"]: x for x in json.load(r)["data"]}
    m = idx["MMSCI"]
    valor = m.get("price") or m.get("trade")
    ccl = next(float(d["venta"]) for d in dolares if d["casa"] == "contadoconliqui")
    save("merval", [{"valor": valor, "var_pct": round(m["variation"] * 100, 2), "ccl": ccl,
                     "usd": round(valor / ccl, 2), "fecha": m["date"]}],
         "https://open.bymadata.com.ar (índice MSCI MERVAL)")
    ruta = f"{OUT}/merval_hist.json"
    try:
        filas = {r["fecha"]: r for r in json.load(open(ruta, encoding="utf-8"))["rows"]}
    except (OSError, ValueError, KeyError):
        filas = {}
    filas[m["date"]] = {"fecha": m["date"], "ars": valor, "usd": round(valor / ccl, 2)}
    save("merval_hist", [filas[k] for k in sorted(filas)], "Guardado por este tablero desde dic-2026 (BYMA)")


# --- Panel líder en dólares CCL, último año: índice propio, promedio simple, base 100 ---
def panel_usd():
    series = {}
    for t in LIDER:
        try:
            series[t] = {r["date"]: r["c"] for r in get(f"https://data912.com/historical/stocks/{t}") if r["date"] >= desde}
        except Exception:  # noqa: BLE001
            continue
    fechas = sorted(set.intersection(*[set(s) for s in series.values()]))
    base = {t: s[fechas[0]] / ccl_en(fechas[0]) for t, s in series.items()}
    rows = []
    for f in fechas:
        c = ccl_en(f)
        if not c:
            continue
        rows.append({"fecha": f, "indice": round(sum(s[f] / c / base[t] for t, s in series.items()) / len(series) * 100, 2)})
    save("panel_usd", rows, "data912.com/historical/stocks + CCL de argentinadatos (índice propio)")


# --- Inflación mensual (INDEC) y tasas en pesos pasadas a mensual ---
def inflacion_tasas():
    inf = get("https://api.argentinadatos.com/v1/finanzas/indices/inflacion")[-13:]
    save("inflacion", [{"mes": r["fecha"][:7], "pct": r["valor"]} for r in inf],
         "https://api.argentinadatos.com/v1/finanzas/indices/inflacion (INDEC)")
    pf = get("https://api.argentinadatos.com/v1/finanzas/tasas/plazoFijo")
    grandes = ["NACION", "GALICIA", "BBVA", "SANTANDER", "PROVINCIA DE BUENO", "MACRO"]
    tnas = [x["tnaClientes"] for x in pf if x.get("tnaClientes") and any(g in x["entidad"].upper() for g in grandes)]
    tasas = []
    if tnas:
        tna = sum(tnas) / len(tnas) * 100
        tasas.append({"id": "pf", "nombre": "Plazo fijo 30 días (bancos grandes)", "tna_pct": round(tna, 2),
                      "tem_pct": round(tna * 30 / 365, 2)})
    try:
        cau = {r["id"]: r for r in json.load(open(f"{OUT}/caucion.json", encoding="utf-8"))["rows"]}
        if "ARS-30" in cau:
            tna = cau["ARS-30"]["tna_pct"]
            tasas.append({"id": "cau", "nombre": "Caución 30 días", "tna_pct": tna, "tem_pct": round(tna * 30 / 365, 2)})
    except (OSError, ValueError, KeyError):
        pass
    lecaps = [r for r in pesos if r.get("tem_pct") is not None]
    if lecaps:
        cortas = sorted(lecaps, key=lambda r: r["dias"])
        for r, nom in [(cortas[0], "Lecap más corta"), (cortas[-1], "Lecap/Boncap más larga")]:
            tasas.append({"id": r["ticker"], "nombre": f"{nom} ({r['ticker']})", "tna_pct": r["tna_pct"], "tem_pct": r["tem_pct"]})
    ult = inf[-1]["valor"]
    for t in tasas:
        t["real_pct"] = round(((1 + t["tem_pct"] / 100) / (1 + ult / 100) - 1) * 100, 2)
    save("tasas", tasas, "argentinadatos (plazo fijo), BYMA (caución), data912 (Lecaps)")


# --- Boncer: TIR real (por encima del CER) ---
BONCER = {  # emisión, vencimiento, cupón %, amortizaciones [(fecha, % del original)], día de pago de cupón
    "TZXM7": (date(2024, 5, 17), date(2027, 3, 31), 0, None),
    "TZXY7": (date(2025, 12, 15), date(2027, 5, 31), 0, None),
    "TZX27": (date(2024, 2, 1), date(2027, 6, 30), 0, None),
    "TZXS7": (date(2026, 3, 31), date(2027, 9, 30), 0, None),
    "TZXO7": (date(2026, 6, 29), date(2027, 10, 29), 0, None),
    "TZXD7": (date(2024, 3, 15), date(2027, 12, 15), 0, None),
    "TZX28": (date(2024, 2, 1), date(2028, 6, 30), 0, None),
    "TX28": (date(2020, 9, 4), date(2028, 11, 9), 2.25, [(date(2024 + i // 2, 5 if i % 2 == 0 else 11, 9), 10) for i in range(10)]),
    "TX31": (date(2022, 5, 31), date(2031, 11, 30), 2.5, [(date(2027 + i // 2, 5 if i % 2 == 0 else 11, 30), 10) for i in range(10)]),
}


def boncer():
    cer = {r["fecha"]: r["valor"] for r in get("https://api.argentinadatos.com/v1/finanzas/indices/cer")}

    def cer_en(d):
        for k in range(10):
            v = cer.get((d - timedelta(days=k)).isoformat())
            if v:
                return v
        raise KeyError(d)
    hoy = cer_en(dias_habiles_antes(liq_p, 10))
    for r in pesos:
        if r["ticker"] not in BONCER:
            continue
        emi, vto, cup, amort = BONCER[r["ticker"]]
        coef = hoy / cer_en(dias_habiles_antes(emi, 10))
        if not amort:
            flujos = [(vto, 100.0)]
        else:
            # Flujos reales cada 100 nominales originales (sin inflación futura): cupón semestral + cuota.
            resid = 100.0 - sum(p for f, p in amort if f <= liq_p)
            fechas = sorted({f for f, _ in amort} | {vto})
            prox = [f for f in fechas if f > liq_p]
            flujos = []
            for f in prox:
                a = dict(amort).get(f, 0.0)
                flujos.append((f, resid * cup / 100 / 2 + a))
                resid -= a
        flujos = [(f, x * coef) for f, x in flujos]
        lo, hi = -0.5, 3.0
        for _ in range(100):
            y = (lo + hi) / 2
            pv = sum(x / (1 + y) ** ((f - liq_p).days / 365) for f, x in flujos)
            lo, hi = (y, hi) if pv > r["precio"] else (lo, y)
        r["vence"] = vto.isoformat()
        r["tir_real_pct"] = round(y * 100, 2)
        r["dias"] = (vto - liq_p).days
    save("bonos_pesos", pesos, "https://data912.com/live/arg_notes, https://data912.com/live/arg_bonds, CER de argentinadatos")


# --- Calendario de pagos: próximos 6 meses, cada 100 nominales originales (USD) ---
def calendario():
    hasta = liq + timedelta(days=183)
    rows = []
    for tk, (nombre, ley) in BONOS.items():
        t = TERMINOS[tk[2:4]]
        amort = dict(zip(t["amort"], t["cuotas"]))
        resid = 100.0
        for d in sorted(d for d in semestres(2021, 1, 52) if d <= t["amort"][-1]):
            tasa = next(x for h, x in t["cupon"] if d <= h)
            a = amort.get(d, 0.0)
            if liq < d <= hasta:
                cup = resid * tasa / 100 / 2
                rows.append({"fecha": d.isoformat(), "ticker": tk, "bono": nombre, "tipo": "Soberano",
                             "cupon": round(cup, 4), "amort": round(a, 4), "total": round(cup + a, 4)})
            resid -= a
    for o in obligaciones.CORP:
        for f, cup, a in obligaciones.flujos(o, liq):
            if f <= hasta:
                rows.append({"fecha": f.isoformat(), "ticker": o["t"] + "C", "bono": o["nombre"],
                             "tipo": "Provincia" if o["tipo"] == "prov" else "Empresa",
                             "cupon": round(cup, 4), "amort": round(a, 4), "total": round(cup + a, 4)})
    rows.sort(key=lambda r: (r["fecha"], r["ticker"]))
    save("calendario", rows, "Condiciones de emisión (canje 2020 y fichas técnicas de BYMA)")


# --- Historia de cada bono soberano (último año): precio limpio y TIR semestral ---
def bonos_hist():
    out = {}
    for tk in BONOS:
        filas = []
        datos = get(f"https://data912.com/historical/bonds/{tk}")
        if not isinstance(datos, list):
            # Sin historia en cable: precio en pesos dividido por el CCL de cada día.
            datos = get(f"https://data912.com/historical/bonds/{tk[:-1]}")
            if not isinstance(datos, list):
                continue
            datos = [dict(r, c=r["c"] / ccl_en(r["date"])) for r in datos
                     if r.get("c") and r["date"] >= desde and ccl_en(r["date"])]
        for r in datos:
            if r["date"] < desde or not r.get("c"):
                continue
            d = date.fromisoformat(r["date"]) + timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
            a = analizar(tk[2:4], r["c"], d)
            if a:
                filas.append([r["date"], a["precio_limpio"], a["tir_sa_pct"]])
        out[tk] = filas
    with open(f"{OUT}/bonos_hist.json", "w", encoding="utf-8") as f:
        json.dump({"rows": [{"ticker": k, "serie": v} for k, v in out.items()], "fuente": "data912.com/historical/bonds",
                   "descargado": NOW}, f, ensure_ascii=False, separators=(",", ":"))
    print("bonos_hist", len(out))


bloque("merval", merval)
bloque("inflacion/tasas", inflacion_tasas)
bloque("boncer", boncer)
bloque("calendario", calendario)
# Las series largas cambian una vez por día: se recalculan solo si el archivo tiene más de 6 horas.
for nombre, fn in [("panel_usd", panel_usd), ("bonos_hist", bonos_hist)]:
    try:
        bajado = json.load(open(f"{OUT}/{nombre}.json", encoding="utf-8"))["descargado"]
        viejo = datetime.now(timezone.utc) - datetime.fromisoformat(bajado.replace("Z", "+00:00")) > timedelta(hours=6)
    except (OSError, ValueError, KeyError):
        viejo = True
    if viejo or "--todo" in sys.argv:
        bloque(nombre, fn)
