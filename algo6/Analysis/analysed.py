import pandas as pd
import numpy as np

from historical import get_all_historical_dfs
from CPR_Analysis import get_cpr_values


# ================= Helper Functions =================

def EMA(series, period):
    return series.ewm(span=period, adjust=False).mean()

def SMA(series, period):
    return series.rolling(period).mean()

def RSI(series, period=14):
    delta = series.diff()
    gain = np.where(delta > 0, delta, 0)
    loss = np.where(delta < 0, -delta, 0)

    avg_gain = pd.Series(gain).rolling(period).mean()
    avg_loss = pd.Series(loss).rolling(period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    return rsi


def ADX(high, low, close, period=14):
    plus_dm = high.diff()
    minus_dm = low.diff().abs()

    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)

    plus_di = 100 * (plus_dm.rolling(period).sum() / tr.rolling(period).sum())
    minus_di = 100 * (minus_dm.rolling(period).sum() / tr.rolling(period).sum())

    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)

    adx = dx.rolling(period).mean()

    return plus_di, minus_di, adx


def BollingerBands(close, period=20, std=2):
    sma = close.rolling(period).mean()
    std_dev = close.rolling(period).std()

    upper = sma + std * std_dev
    lower = sma - std * std_dev

    return sma, upper, lower


# ================= Main Analysis Function =================

def analyse_latest(symbol, df):

    if df is None or df.empty:
        print(f"No data for {symbol}")
        return None

    latest = df.iloc[-1]

    ema5 = EMA(df['close'], 5).iloc[-1]
    ema9 = EMA(df['close'], 9).iloc[-1]
    ema14 = EMA(df['close'], 14).iloc[-1]
    sma20 = SMA(df['close'], 20).iloc[-1]

    ema5_prev = EMA(df['close'], 5).iloc[-2]
    ema9_prev = EMA(df['close'], 9).iloc[-2]

    emaDiffNow = abs(ema5 - ema9)
    emaDiffPrev = abs(ema5_prev - ema9_prev)

    gap_x = emaDiffNow / emaDiffPrev if emaDiffPrev != 0 else np.nan

    rsi = RSI(df['close'], 14).iloc[-1]

    plusDI, minusDI, adxValue = ADX(df['high'], df['low'], df['close'], 14)

    plusDI = plusDI.iloc[-1]
    minusDI = minusDI.iloc[-1]
    adxValue = adxValue.iloc[-1]

    middle, upper, lower = BollingerBands(df['close'], 20, 2)

    middle = middle.iloc[-1]
    upper = upper.iloc[-1]
    lower = lower.iloc[-1]

    vma = EMA(df['volume'], 5).iloc[-1]
    VMA = EMA(df['volume'], 1000).iloc[-1]
    vmagaps = vma - VMA

    # ========== CPR from external module ==========
    cpr = get_cpr_values(symbol + "/USDT")

    # ========== Trading Logic ==========
    BuyTst = ema5 > ema5_prev and emaDiffNow > 2 * emaDiffPrev
    SellTst = ema5 < ema5_prev and emaDiffNow > 2 * emaDiffPrev and ema5 > sma20

    sl = latest['low'] if BuyTst else latest['high'] if SellTst else np.nan
    sltxt = "Crosses Below " if BuyTst else "Crosses Above " if SellTst else ""

    summary = {
        'symbol': symbol,
        'close': latest['close'],

        'EMA5': round(ema5, 4),
        'EMA9': round(ema9, 4),
        'EMA14': round(ema14, 4),
        'SMA20': round(sma20, 4),

        'emaDiffNow': round(emaDiffNow, 4),
        'emaDiffPrev': round(emaDiffPrev, 4),
        'gap_x': round(gap_x, 4) if not np.isnan(gap_x) else None,

        'RSI': round(rsi, 2),
        'ADX': round(adxValue, 2),
        '+DI': round(plusDI, 2),
        '-DI': round(minusDI, 2),

        'BB_Middle': round(middle, 4),
        'BB_Upper': round(upper, 4),
        'BB_Lower': round(lower, 4),

        'VMA5': round(vma, 2),
        'VMA1000': round(VMA, 2),
        'vmagaps': round(vmagaps, 2),

        # ===== CPR Data =====
        'CPR_P': cpr["P"] if cpr else None,
        'CPR_BC': cpr["BC"] if cpr else None,
        'CPR_TC': cpr["TC"] if cpr else None,
        'CPR_Width': cpr["Width"] if cpr else None,
        'CPR_PTA': cpr["Width_Label_PTA"] if cpr else None,
        'CPR_PWA': cpr["Width_Label_PWA"] if cpr else None,

        'BuySignal': BuyTst,
        'SellSignal': SellTst,

        'SL': sltxt + str(sl)
    }

    return summary


# ================= Main Execution =================

if __name__ == "__main__":

    print("\nFetching Historical Data...\n")

    all_data = get_all_historical_dfs()

    results = []

    for symbol, df in all_data.items():
        print(f"Analysing {symbol} ...")

        res = analyse_latest(symbol, df)

        if res:
            results.append(res)

    final_df = pd.DataFrame(results)

    # ===== FULL DISPLAY SETTINGS =====
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_rows', None)
    pd.set_option('display.width', 1000)
    pd.set_option('display.colheader_justify', 'center')
    pd.set_option('display.float_format', '{:.4f}'.format)

    print("\n===== FULL DATAFRAME OUTPUT =====\n")
    print(final_df.to_string())

    # Save full analysis
    final_df.to_json("latest_analysis.json", orient="records", indent=4)
    final_df.to_csv("latest_analysis.csv", index=False)

    print("\n✅ Analysis saved as:")
    print(" - latest_analysis.json")
    print(" - latest_analysis.csv\n")