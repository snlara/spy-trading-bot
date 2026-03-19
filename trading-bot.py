import alpaca_trade_api as tradeapi
import pandas_ta as ta
import pandas as pd
import time

# 1. Credentials
API_KEY = 'YOUR_API_KEY'
SECRET_KEY = 'YOUR_SECRET_KEY'
BASE_URL = 'https://paper-api.alpaca.markets'

api = tradeapi.REST(API_KEY, SECRET_KEY, BASE_URL, api_version='v2')

SYMBOL = "SPY"
MAX_QTY = 5

print("--- Bot Started: Monitoring SPY 1-Min RSI ---")

# 2. THE CONTINUOUS LOOP
while True:
    try:
        # Check current position
        try:
            position = api.get_position(SYMBOL)
            current_qty = int(position.qty)
        except:
            current_qty = 0

        # Only look for trades if we are under the 5-share limit
        if current_qty < MAX_QTY:
            # Fetch last 20 minutes of data
            bars = api.get_bars(SYMBOL, tradeapi.TimeFrame.Minute, limit=20).df
            
            # Calculate RSI
            rsi_series = ta.rsi(bars['close'], length=14)
            current_rsi = rsi_series.iloc[-1]
            
            print(f"Time: {pd.Timestamp.now().strftime('%H:%M:%S')} | RSI: {current_rsi:.2f} | Shares: {current_qty}")

            # Logic: If RSI < 30, Buy
            if current_rsi < 30:
                print(">>> RSI Alert! Buying 1 share of SPY...")
                api.submit_order(
                    symbol=SYMBOL, qty=1, side='buy', type='market', time_in_force='gtc'
                )
                
                # Wait 5 minutes before checking again (per your rule)
                print("Trade placed. Sleeping for 5 minutes...")
                time.sleep(300) 
        else:
            print(f"Max shares ({MAX_QTY}) reached. Monitoring...")

    except Exception as e:
        print(f"An error occurred: {e}")

    # 3. Wait 60 seconds before the next check
    time.sleep(60)
