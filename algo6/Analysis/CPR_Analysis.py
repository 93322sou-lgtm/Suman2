import ccxt
import pandas as pd
import time
import json
from datetime import datetime, timedelta

exchange = ccxt.delta()
symbols = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "XRP/USDT"]
ncpr = 1.5  # Pine Script-এর ncpr সমান

def get_cpr_values(symbol):
    since = exchange.parse8601((datetime.utcnow() - timedelta(days=2)).strftime('%Y-%m-%dT00:00:00Z'))
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe='1d', since=since, limit=2)
    if len(ohlcv) < 2:
        return None

    yesterday = ohlcv[-2]
    today = ohlcv[-1]

    _, open_y, high_y, low_y, close_y, _ = yesterday
    _, open_t, high_t, low_t, close_t, _ = today

    # গতকালের CPR
    tc_y = (high_y + low_y + close_y) / 3
    bc_y = (high_y + low_y) / 2
    p_y = (tc_y + bc_y + close_y) / 3
    TCY = max(tc_y, p_y, bc_y)
    BCY = min(tc_y, p_y, bc_y)
    PY = (tc_y + bc_y + p_y) - (TCY + BCY)
    width_y = TCY - BCY

    # আজকের CPR
    tc = (high_t + low_t + close_t) / 3
    bc = (high_t + low_t) / 2
    p = (tc + bc + close_t) / 3
    TC = max(tc, p, bc)
    BC = min(tc, p, bc)
    P = (tc + bc + p) - (TC + BC)
    width = TC - BC

    # --- Logic 1: PTA (Trend type based on CPR position) ---
    if BC > TCY:
        label_pta = "Ascending CPR"
    elif TC < BCY:
        label_pta = "Descending CPR"
    elif TC < TCY and BC > BCY:
        label_pta = "Consolidation"
    elif TC > TCY and BC < BCY:
        label_pta = "RangeBound"
    elif TC > TCY and TCY > BC and BC > BCY:
        label_pta = "Bullish Move"
    elif BC < BCY and BCY < TC and TC < TCY:
        label_pta = "Bearish Move"
    else:
        label_pta = "Neutral"

    # --- Logic 2: PWA (Width comparison logic) ---
    if width < (width_y / 2):
        label_pwa = "Narrow"
    elif width > (width_y * 2):
        label_pwa = "Wide"
    elif width < (width_y / ncpr):
        label_pwa = "Breakout"
    else:
        label_pwa = "Normal"

    # --- Additional Width Logic Columns ---
    # Old Width logic
    Width_logic1 = abs(high_t - low_t)
    WidthY_logic1 = abs(high_y - low_y)

    # New Width logic (custom alternative formula)
    Width_logic2 = abs((high_t - open_t) - (close_t - low_t))
    WidthY_logic2 = abs((high_y - close_y) - (open_y - low_y))

    return {
        "symbol": symbol.replace("/USDT", ""),
        "close": close_t,
        "TC": round(TC, 2),
        "BC": round(BC, 2),
        "P": round(P, 2),
        "TCY": round(TCY, 2),
        "BCY": round(BCY, 2),
        "PY": round(PY, 2),
        "Width": round(width, 4),
        "WidthY": round(width_y, 4),
        "Width_logic1": round(Width_logic1, 4),
        "WidthY_logic1": round(WidthY_logic1, 4),
        "Width_logic2": round(Width_logic2, 4),
        "WidthY_logic2": round(WidthY_logic2, 4),
        "Width_Label_PTA": label_pta,
        "Width_Label_PWA": label_pwa
    }

def update_json():
    data = []
    for sym in symbols:
        values = get_cpr_values(sym)
        if values:
            data.append(values)

    df = pd.DataFrame(data)
    print("\nUpdated CPR DataFrame:\n", df)
    df.to_json("cpr_analysis.json", orient="records", indent=4)
    print("\n✅ JSON saved as cpr_analysis.json\n")
    return df

# --- Main Loop: Update only when a new daily candle starts ---
last_day = None
print("🔄 Starting CPR Monitor...")

while True:
    current_day = datetime.utcnow().strftime('%Y-%m-%d')
    if current_day != last_day:
        print(f"\n📅 New daily candle detected: {current_day}")
        df = update_json()
        last_day = current_day
    else:
        print(f"⏳ Waiting for next daily candle... ({current_day})")
    time.sleep(3600)  # check every hour