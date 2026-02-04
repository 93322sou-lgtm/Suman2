# historical.py
import requests
import pandas as pd
import numpy as np
import time

# ----------------------
# Configurable settings
# ----------------------
SYMBOLS = ["BTCUSD", "ETHUSD", "SOLUSD"]  # Add more symbols as needed
RESOLUTION = "5m"
CANDLE_COUNT = 200  # Number of candles to fetch

# ----------------------
# Fetch candles
# ----------------------
def fetch_candles(symbol, resolution=RESOLUTION, count=CANDLE_COUNT):
    """
    Fetch historical candles from Delta Exchange
    """
    end_time = int(time.time())
    tf_seconds = {"1m":60, "5m":300, "15m":900, "30m":1800, "1h":3600, "1d":86400}
    sec = tf_seconds.get(resolution, 300)
    start_time = end_time - (sec * count)

    url = "https://api.india.delta.exchange/v2/history/candles"
    params = {"resolution": resolution, "symbol": symbol, "start": start_time, "end": end_time}
    try:
        r = requests.get(url, params=params)
        data = r.json()
        if "result" not in data:
            return None
        df = pd.DataFrame(data["result"])
        df["time"] = pd.to_datetime(df["time"], unit="s")
        df = df[["time","open","high","low","close","volume"]].sort_values("time")
        df["symbol"] = symbol
        return df
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return None

# ----------------------
# Add indicators
# ----------------------
def add_indicators(df):
    """
    Add EMA, SMA, Bollinger Bands, RSI, ADX/DMI, Volume MA, EMA gaps
    """
    for period in [5,9,14,20]:
        df[f"EMA_{period}"] = df["close"].ewm(span=period, adjust=False).mean()

    df["SMA_20"] = df["close"].rolling(20).mean()

    # Bollinger Bands
    sma20 = df["close"].rolling(20).mean()
    std20 = df["close"].rolling(20).std()
    df["BB_upper"] = sma20 + 2*std20
    df["BB_middle"] = sma20
    df["BB_lower"] = sma20 - 2*std20

    # RSI
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1+rs))

    # ADX / DMI
    high = df["high"]
    low = df["low"]
    close = df["close"]
    plus_dm = high.diff()
    minus_dm = -low.diff()
    plus_dm[plus_dm<0]=0
    minus_dm[minus_dm<0]=0
    tr = pd.concat([high-low, (high-close.shift()).abs(), (low-close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()
    df["+DI"] = 100*(plus_dm.rolling(14).mean()/atr)
    df["-DI"] = 100*(minus_dm.rolling(14).mean()/atr)
    df["DX"] = (df["+DI"]-df["-DI"]).abs()/(df["+DI"]+df["-DI"])*100
    df["ADX"] = df["DX"].rolling(14).mean()

    # Volume
    df["VMA_5"] = df["volume"].rolling(5).mean()
    df["VMA_1000"] = df["volume"].rolling(1000).mean()
    df["VMA_gap"] = df["VMA_5"] - df["VMA_1000"]

    # EMA Gaps
    df["EMA5_9_gap"] = df["EMA_5"] - df["EMA_9"]
    df["EMA_gap_ratio"] = df["EMA5_9_gap"] / df["EMA5_9_gap"].shift(1)

    return df

# ----------------------
# Convenience function
# ----------------------
def get_dataframe_with_indicators(symbol, resolution='5m', count=50):
    df = fetch_candles(symbol, resolution, count)
    if df is None:
        return None
    df = add_indicators(df)
    return df

# ----------------------
# Get all symbols
# ----------------------
def get_all_historical_dfs():
    data = {}
    for sym in SYMBOLS:
        df = get_dataframe_with_indicators(sym)
        if df is not None:
            data[sym] = df
    return data