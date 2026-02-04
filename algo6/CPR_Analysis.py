import ccxt
from datetime import datetime, timedelta

exchange = ccxt.delta()

ncpr = 1.5

def get_cpr_values(symbol):

    since = exchange.parse8601(
        (datetime.utcnow() - timedelta(days=2)).strftime('%Y-%m-%dT00:00:00Z')
    )

    ohlcv = exchange.fetch_ohlcv(symbol, timeframe='1d', since=since, limit=2)

    if len(ohlcv) < 2:
        return None

    yesterday = ohlcv[-2]
    today = ohlcv[-1]

    _, open_y, high_y, low_y, close_y, _ = yesterday
    _, open_t, high_t, low_t, close_t, _ = today

    tc_y = (high_y + low_y + close_y) / 3
    bc_y = (high_y + low_y) / 2
    p_y = (tc_y + bc_y + close_y) / 3

    TCY = max(tc_y, p_y, bc_y)
    BCY = min(tc_y, p_y, bc_y)
    PY = (tc_y + bc_y + p_y) - (TCY + BCY)

    width_y = TCY - BCY

    tc = (high_t + low_t + close_t) / 3
    bc = (high_t + low_t) / 2
    p = (tc + bc + close_t) / 3

    TC = max(tc, p, bc)
    BC = min(tc, p, bc)
    P = (tc + bc + p) - (TC + BC)

    width = TC - BC

    # PTA Logic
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

    # PWA Logic
    if width < (width_y / 2):
        label_pwa = "Narrow"
    elif width > (width_y * 2):
        label_pwa = "Wide"
    elif width < (width_y / ncpr):
        label_pwa = "Breakout"
    else:
        label_pwa = "Normal"

    Width_logic1 = abs(high_t - low_t)
    WidthY_logic1 = abs(high_y - low_y)

    Width_logic2 = abs((high_t - open_t) - (close_t - low_t))
    WidthY_logic2 = abs((high_y - close_y) - (open_y - low_y))

    return {
        "P": round(P, 2),
        "TC": round(TC, 2),
        "BC": round(BC, 2),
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