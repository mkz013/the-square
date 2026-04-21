from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from data_engine import fetch_and_process_data

# Initialize the API
app = FastAPI(title="The Square - Trading Terminal Core")

# Enable CORS (Cross-Origin Resource Sharing)
# This is mandatory because in Phase 2, your Web UI (HTML/JS) will be making 
# requests to this API from a browser, which triggers security blocks without CORS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def health_check():
    """Basic endpoint to verify the Pi backend is running."""
    return {"status": "online", "system": "The Square Brain Active"}

@app.get("/api/v1/market/data")
async def get_market_data(symbol: str = "BTC/USDT", timeframe: str = "1h", limit: int = 100):
    """
    Endpoint that triggers the CCXT data pull and Pandas calculations.
    """
    try:
        # Await the asynchronous data engine
        processed_data = await fetch_and_process_data(symbol, timeframe, limit)
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "data": processed_data
        }
    except Exception as e:
        # Return a clean 500 error if Binance API is down or limits are hit
        raise HTTPException(status_code=500, detail=str(e))