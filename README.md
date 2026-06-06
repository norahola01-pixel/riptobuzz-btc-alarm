# ⚡ CriptoBuzz — Reporte Diario BTC/USDT

Reporte automático enviado por **Telegram** todos los días a las **9:30 AM ET** (apertura New York).

Analiza las velas diarias de BTC/USDT usando la **Metodología de Desplazamiento**: si hubo desplazamiento alcista o bajista, el bias del día y el objetivo de precio.

---

## 📋 SETUP COMPLETO — PASO A PASO

### PASO 1 — Crear tu bot de Telegram

1. Abrí Telegram y buscá `@BotFather`
2. Escribí `/newbot`
3. Poné el nombre que quieras (ej: `CriptoBuzz Alarmas`)
4. Poné el username (ej: `criptobuzz_btc_bot`)
5. BotFather te da un **token** → guardalo, lo vas a necesitar
   ```
   Ejemplo: 7412345678:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### PASO 2 — Obtener tu Chat ID

1. Buscá tu bot en Telegram y escribile cualquier mensaje (ej: `/start`)
2. Abrí este link en el navegador (reemplazá TU_TOKEN):
   ```
   https://api.telegram.org/botTU_TOKEN/getUpdates
   ```
3. Buscá `"chat":{"id":` en el resultado → ese número es tu **Chat ID**
   ```
   Ejemplo: 987654321
   ```

> 💡 Si querés que el bot mande a un **grupo o canal**, agregalo al grupo,
> hacelo admin, y usá el chat_id del grupo (empieza con -100...).

### PASO 3 — Crear el repositorio en GitHub

1. Entrá a [github.com](https://github.com) y creá una cuenta gratis si no tenés
2. Clic en **New repository**
3. Nombre: `criptobuzz-btc-alarm` (o el que quieras)
4. Marcalo como **Private** (recomendado)
5. Clic en **Create repository**

### PASO 4 — Subir los archivos

Opción A — Desde la web (más simple):
1. En tu repo → **Add file → Upload files**
2. Subí los archivos manteniendo la estructura de carpetas:
   ```
   .github/
     workflows/
       btc_report.yml
   scripts/
     btc_report.py
   README.md
   ```

Opción B — Desde terminal (si tenés git):
```bash
git clone https://github.com/TU_USUARIO/criptobuzz-btc-alarm
cd criptobuzz-btc-alarm
# copiá los archivos acá
git add .
git commit -m "Setup CriptoBuzz BTC alarm"
git push
```

### PASO 5 — Configurar los Secrets (credenciales)

1. En tu repo → **Settings** → **Secrets and variables** → **Actions**
2. Clic en **New repository secret**
3. Agregá los dos secrets:

| Name | Value |
|------|-------|
| `TELEGRAM_TOKEN` | El token de BotFather (ej: `7412345678:AAHxxx...`) |
| `TELEGRAM_CHAT_ID` | Tu Chat ID (ej: `987654321`) |

### PASO 6 — Habilitar Actions

1. En tu repo → pestaña **Actions**
2. Si te pide confirmar, clic en **I understand my workflows, go ahead and enable them**

### PASO 7 — Probar manualmente

1. En tu repo → **Actions** → **CriptoBuzz — Reporte Diario BTC/USDT**
2. Clic en **Run workflow** → **Run workflow** (botón verde)
3. Esperá ~30 segundos → revisá tu Telegram 📱

---

## ⏰ Horario de envío

El reporte se envía automáticamente:
- **Lunes a Viernes a las 9:30 AM ET**
- Horario ET = UTC-4 en verano (abril–noviembre), UTC-5 en invierno

Si necesitás cambiar el horario, editá esta línea en `btc_report.yml`:
```yaml
- cron: '30 13 * * 1-5'   # 9:30 AM EDT (verano)
# - cron: '30 14 * * 1-5' # 9:30 AM EST (invierno — descomentar esta)
```

---

## 📊 ¿Qué incluye el reporte?

```
⚡ CRIPTOBUZZ — REPORTE DIARIO BTC/USDT
📅 05/06/2026 09:30 ET | Apertura New York

🕯️ VELA ANTERIOR — 04 Jun 2026 🔴
┌ Open:  $66,739
├ High:  $67,477  ← nivel clave
├ Low:   $61,500  ← nivel clave
└ Close: $64,317 (-3.94%)

🕯️ VELA ACTUAL — 05 Jun 2026 🔴
┌ Open:  $63,812
├ High:  $64,352
├ Low:   $61,394
└ Close: $61,094 (-4.25%)

🔍 ANÁLISIS DE DESPLAZAMIENTO
✅ DESPLAZAMIENTO BAJISTA CONFIRMADO

• ¿Sacó el LOW anterior ($61,500)?  ✅ SÍ
• ¿Cerró por debajo?               ✅ SÍ

🔴 BIAS HOY: BAJISTA 🔴
🎯 Objetivo: Siguiente LOW — $61,394
⚡ Señal: SHORT
🛑 Invalidación: Cierre por encima de $64,352
```

---

## 🔧 Fuente de datos

- **Exchange:** Binance (API pública, sin API key requerida)
- **Par:** BTCUSDT
- **Temporalidad:** Diaria (1d)
- **Endpoint:** `https://api.binance.com/api/v3/klines`

---

## ⚠️ Disclaimer

Este sistema es solo para fines educativos y de referencia.  
No es consejo financiero. El trading implica riesgo de pérdida de capital.  
Siempre gestioná el riesgo: máximo 2% por operación, máximo 5x de apalancamiento.
