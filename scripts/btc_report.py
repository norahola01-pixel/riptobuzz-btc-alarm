"""
CriptoBuzz — Reporte Diario BTC/USDT
Metodología de Desplazamiento en Velas Diarias
Se ejecuta a las 9:30 AM ET (apertura New York) todos los días hábiles
"""

import os
import requests
from datetime import datetime, timezone, timedelta

# ─── CONFIG ──────────────────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
BINANCE_URL = "https://api.binance.com/api/v3/klines"
SYMBOL = "BTCUSDT"
INTERVAL = "1d"

# ─── FETCH VELAS ─────────────────────────────────────────────────────────────
def get_daily_candles(limit=3):
    """Trae las últimas N velas diarias de Binance."""
    params = {
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "limit": limit,
    }
    r = requests.get(BINANCE_URL, params=params, timeout=10)
    r.raise_for_status()
    raw = r.json()

    candles = []
    for c in raw:
        candles.append({
            "open_time": datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc),
            "open":  float(c[1]),
            "high":  float(c[2]),
            "low":   float(c[3]),
            "close": float(c[4]),
            "volume": float(c[5]),
        })
    return candles

# ─── LÓGICA DE DESPLAZAMIENTO ─────────────────────────────────────────────────
def analizar_desplazamiento(vela_anterior, vela_actual):
    """
    Regla: ¿La vela actual sacó el HIGH o LOW anterior y CERRÓ más allá?
    Retorna dict con bias, desplazamiento, objetivo y detalles.
    """
    h_ant = vela_anterior["high"]
    l_ant = vela_anterior["low"]
    c_act = vela_actual["close"]
    h_act = vela_actual["high"]
    l_act = vela_actual["low"]

    # ── Desplazamiento ALCISTA ─────────────────────────────────────────────
    saco_high   = h_act > h_ant
    cerro_arriba = c_act > h_ant
    despl_alcista = saco_high and cerro_arriba

    # ── Desplazamiento BAJISTA ─────────────────────────────────────────────
    saco_low    = l_act < l_ant
    cerro_abajo = c_act < l_ant
    despl_bajista = saco_low and cerro_abajo

    # ── Falsos movimientos (sin desplazamiento) ────────────────────────────
    falso_alcista = saco_high and not cerro_arriba   # sacó high pero cerró abajo
    falso_bajista = saco_low  and not cerro_abajo    # sacó low pero cerró arriba

    # ── Determinar bias y objetivo ─────────────────────────────────────────
    if despl_alcista:
        bias = "ALCISTA 🟢"
        desplazamiento = "✅ DESPLAZAMIENTO ALCISTA CONFIRMADO"
        objetivo = f"Siguiente HIGH — el precio buscará superar {fmt(h_act)}"
        objetivo_precio = h_act
        emoji_bias = "🟢"
        senal = "LONG"
        invalidacion = f"Cierre diario por DEBAJO de {fmt(l_act)}"

    elif despl_bajista:
        bias = "BAJISTA 🔴"
        desplazamiento = "✅ DESPLAZAMIENTO BAJISTA CONFIRMADO"
        objetivo = f"Siguiente LOW — el precio buscará perforar {fmt(l_act)}"
        objetivo_precio = l_act
        emoji_bias = "🔴"
        senal = "SHORT"
        invalidacion = f"Cierre diario por ENCIMA de {fmt(h_act)}"

    elif falso_alcista:
        bias = "BAJISTA 🔴"
        desplazamiento = "❌ FALSO MOVIMIENTO ALCISTA (sacó high, no cerró arriba)"
        objetivo = f"El precio irá a buscar el LOW anterior: {fmt(l_ant)}"
        objetivo_precio = l_ant
        emoji_bias = "🔴"
        senal = "SHORT"
        invalidacion = f"Cierre diario por ENCIMA de {fmt(h_ant)}"

    elif falso_bajista:
        bias = "ALCISTA 🟢"
        desplazamiento = "❌ FALSO MOVIMIENTO BAJISTA (sacó low, no cerró abajo)"
        objetivo = f"El precio irá a buscar el HIGH anterior: {fmt(h_ant)}"
        objetivo_precio = h_ant
        emoji_bias = "🟢"
        senal = "LONG"
        invalidacion = f"Cierre diario por DEBAJO de {fmt(l_ant)}"

    else:
        bias = "NEUTRAL ⚪"
        desplazamiento = "⚪ Sin desplazamiento claro (rango interno)"
        objetivo = f"Vigilar rotura de {fmt(h_ant)} o {fmt(l_ant)}"
        objetivo_precio = None
        emoji_bias = "⚪"
        senal = "ESPERAR"
        invalidacion = "N/A — esperar señal clara"

    return {
        "bias": bias,
        "desplazamiento": desplazamiento,
        "objetivo": objetivo,
        "objetivo_precio": objetivo_precio,
        "senal": senal,
        "emoji_bias": emoji_bias,
        "invalidacion": invalidacion,
        "saco_high": saco_high,
        "saco_low": saco_low,
        "cerro_arriba": cerro_arriba,
        "cerro_abajo": cerro_abajo,
    }

# ─── FORMATEO ─────────────────────────────────────────────────────────────────
def fmt(n):
    return f"${n:,.0f}"

def pct(a, b):
    return f"{((b - a) / a * 100):+.2f}%"

def vela_emoji(c):
    return "🟢" if c["close"] >= c["open"] else "🔴"

# ─── CONSTRUIR MENSAJE ────────────────────────────────────────────────────────
def build_message(candles):
    vela_ant = candles[-2]   # vela cerrada del día anterior
    vela_act = candles[-1]   # vela actual (puede estar en curso hoy)

    analisis = analizar_desplazamiento(vela_ant, vela_act)

    fecha_ant = vela_ant["open_time"].strftime("%d %b %Y")
    fecha_act = vela_act["open_time"].strftime("%d %b %Y")

    now_et = datetime.now(timezone(timedelta(hours=-4))).strftime("%d/%m/%Y %H:%M ET")

    # Variación del cuerpo de la vela anterior
    var_ant = pct(vela_ant["open"], vela_ant["close"])
    var_act = pct(vela_act["open"], vela_act["close"])

    # Rango de cada vela
    rango_ant = fmt(vela_ant["high"] - vela_ant["low"])
    rango_act = fmt(vela_act["high"] - vela_act["low"])

    msg = f"""
⚡ *CRIPTOBUZZ — REPORTE DIARIO BTC/USDT*
📅 {now_et} | Apertura New York

━━━━━━━━━━━━━━━━━━━━━━━━━━
🕯️ *VELA ANTERIOR — {fecha_ant}* {vela_emoji(vela_ant)}
┌ Open:  {fmt(vela_ant["open"])}
├ High:  {fmt(vela_ant["high"])}  ← nivel clave
├ Low:   {fmt(vela_ant["low"])}   ← nivel clave
└ Close: {fmt(vela_ant["close"])} ({var_ant})
  Rango: {rango_ant}

━━━━━━━━━━━━━━━━━━━━━━━━━━
🕯️ *VELA ACTUAL — {fecha_act}* {vela_emoji(vela_act)}
┌ Open:  {fmt(vela_act["open"])}
├ High:  {fmt(vela_act["high"])}
├ Low:   {fmt(vela_act["low"])}
└ Close: {fmt(vela_act["close"])} ({var_act})
  Rango: {rango_act}

━━━━━━━━━━━━━━━━━━━━━━━━━━
🔍 *ANÁLISIS DE DESPLAZAMIENTO*
{analisis["desplazamiento"]}

• ¿Sacó el HIGH anterior ({fmt(vela_ant["high"])})?  {"✅ SÍ" if analisis["saco_high"] else "❌ NO"}
• ¿Cerró por encima?                               {"✅ SÍ" if analisis["cerro_arriba"] else "❌ NO"}
• ¿Sacó el LOW anterior ({fmt(vela_ant["low"])})?   {"✅ SÍ" if analisis["saco_low"] else "❌ NO"}
• ¿Cerró por debajo?                               {"✅ SÍ" if analisis["cerro_abajo"] else "❌ NO"}

━━━━━━━━━━━━━━━━━━━━━━━━━━
{analisis["emoji_bias"]} *BIAS HOY: {analisis["bias"]}*
🎯 Objetivo: {analisis["objetivo"]}
⚡ Señal: *{analisis["senal"]}*
🛑 Invalidación: {analisis["invalidacion"]}

━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 *REGLA RECORDATORIO*
Si sacó el extremo Y cerró más allá → Desplazamiento confirmado.
Si sacó pero NO cerró → El precio irá al extremo opuesto.

⚠️ _Solo educativo. Siempre gestioná el riesgo. Máx 2% por operación._
    """.strip()

    return msg

# ─── ENVIAR A TELEGRAM ────────────────────────────────────────────────────────
def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }
    r = requests.post(url, json=payload, timeout=10)
    r.raise_for_status()
    print(f"✅ Mensaje enviado. Response: {r.json().get('ok')}")

# ─── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    print(f"🚀 Iniciando reporte BTC/USDT — {datetime.now(timezone.utc).isoformat()}")
    candles = get_daily_candles(limit=3)

    for c in candles:
        print(f"  {c['open_time'].date()} | O:{c['open']:.0f} H:{c['high']:.0f} L:{c['low']:.0f} C:{c['close']:.0f}")

    msg = build_message(candles)
    print("\n--- MENSAJE ---")
    print(msg)
    print("---------------")

    send_telegram(msg)

if __name__ == "__main__":
    main()
