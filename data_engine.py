import ccxt.async_support as ccxt
import pandas as pd
import pandas_ta as ta

async def fetch_and_process_data(symbol: str = "BTC/USDT", timeframe: str = "1h", limit: int = 100) -> list:
    """
    Fetches OHLCV data from Binance asynchronously and calculates technical indicators.
    """
    # Initialize the Binance exchange asynchronously
    exchange = ccxt.binance({
        'enableRateLimit': True, # Crucial to avoid getting banned by Binance API
    })
    
    try:
        # Step 1.2: Fetch live historical OHLCV
        ohlcv = await exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        
        # Convert raw list data into a Pandas DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # Convert timestamp from milliseconds to a readable datetime format
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        # Step 1.3: Integrate pandas_ta for Technical Analysis
        # calculate RSI (14 periods) and append to DataFrame
        df.ta.rsi(length=14, append=True)
        
        # Calculate MACD (Fast 12, Slow 26, Signal 9) and append to DataFrame
        # This creates 3 columns: MACD_12_26_9, MACDh_12_26_9 (histogram), MACDs_12_26_9 (signal)
        df.ta.macd(fast=12, slow=26, signal=9, append=True)
        
        # Drop rows with NaN values. (Indicators like RSI need 14 periods of history 
        # before they can generate the first number, resulting in empty initial rows).
        df.dropna(inplace=True)
        
        # Convert the DataFrame back into a list of dictionaries for JSON API response
        return df.to_dict(orient='records')
        
    finally:
        # Always close the async session to prevent memory leaks on the Pi
        await exchange.close()