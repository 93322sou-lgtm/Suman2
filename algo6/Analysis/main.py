import time
import pandas as pd

from historical import get_all_historical_dfs
from analysed import analyse_latest
from CPR_analysis import get_cpr_values

SYMBOLS = ["BTCUSD", "ETHUSD", "SOLUSD"]

def run_analysis():

    all_data = get_all_historical_dfs()

    results = []

    for symbol in SYMBOLS:

        df = all_data.get(symbol)

        if df is None:
            continue

        analysis = analyse_latest(symbol, df)

        # Add CPR from ccxt
        cpr = get_cpr_values(symbol.replace("USD", "") + "/USDT")

        if cpr:
            analysis["CPR_P"] = cpr["P"]
            analysis["CPR_BC"] = cpr["BC"]
            analysis["CPR_TC"] = cpr["TC"]
            analysis["CPR_PTA"] = cpr["Width_Label_PTA"]
            analysis["CPR_PWA"] = cpr["Width_Label_PWA"]

        results.append(analysis)

    final_df = pd.DataFrame(results)

    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_rows', None)
    pd.set_option('display.width', 200)

    print("\n===== LIVE ANALYSIS =====\n")
    print(final_df)


if __name__ == "__main__":

    print("🔄 Starting Unified Monitor...")

    while True:

        print("\n📊 Refreshing analysis...\n")

        run_analysis()

        print("\n⏳ Waiting 5 seconds for next refresh...\n")

        time.sleep(5)