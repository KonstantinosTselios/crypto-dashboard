import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH)

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "crypto")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

BINANCE_BASE = "https://api.binance.com/api/v3/klines"
START_DATE = "2024-01-01"
INTERVAL = "1d"
MAX_LIMIT = 1000

def fetch_ohlcv_range(symbol: str, start_date: str, end_date: str, interval="1d"):
    start_ts = int(pd.to_datetime(start_date).timestamp() * 1000)
    end_ts = int(pd.to_datetime(end_date).timestamp() * 1000)
    all_candles = []
    while start_ts < end_ts:
        url = f"{BINANCE_BASE}?symbol={symbol}&interval={interval}&startTime={start_ts}&limit={MAX_LIMIT}"
        resp = requests.get(url)
        if resp.status_code != 200:
            raise Exception(f"Binance API error {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if not data:
            break
        
        all_candles.extend(data)
        start_ts = data[-1][0] + 1 
        time.sleep(0.1)
    
    df = pd.DataFrame(all_candles, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "trades",
        "taker_base_vol", "taker_quote_vol", "ignore"
    ])
    
    df = df[["open_time", "open", "high", "low", "close", "volume"]].copy()
    df["date"] = pd.to_datetime(df["open_time"], unit="ms").dt.date
    df.drop(columns=["open_time"], inplace=True)
    
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)
    
    return df

def update_prices_for_all_coins():
    today = datetime.now().date()
    with engine.begin() as conn:
        coins = conn.execute(text("SELECT coin_id, symbol, binance_symbol FROM crypto.coins WHERE is_active = TRUE")).fetchall()
    
    for coin_id, symbol, bin_symbol in coins:
        with engine.begin() as conn:
            last_date_res = conn.execute(
                text("SELECT MAX(date) FROM crypto.price_ohlcv WHERE coin_id = :coin_id"),
                {"coin_id": coin_id}
            ).fetchone()
        last_date = last_date_res[0]
        
        if last_date:
            fetch_start = (last_date + timedelta(days=1)).strftime("%Y-%m-%d")
        else:
            fetch_start = START_DATE
        
        fetch_end = today.strftime("%Y-%m-%d")
        
        if fetch_start > fetch_end:
            print(f"No new data to fetch for {symbol}")
            continue
        
        print(f"Fetching {symbol} ({bin_symbol}) from {fetch_start} to {fetch_end}...")
        df = fetch_ohlcv_range(bin_symbol, fetch_start, fetch_end, INTERVAL)
        
        if df.empty:
            print(f"No data for {symbol}")
            continue 
        with engine.begin() as conn:
            for _, row in df.iterrows():
                stmt = text("""
                INSERT INTO crypto.price_ohlcv (coin_id, date, open, high, low, close, volume)
                VALUES (:coin_id, :date, :open, :high, :low, :close, :volume)
                ON CONFLICT (coin_id, date)
                DO UPDATE SET
                    open = EXCLUDED.open,
                    high = EXCLUDED.high,
                    low = EXCLUDED.low,
                    close = EXCLUDED.close,
                    volume = EXCLUDED.volume;
                """)
                conn.execute(stmt, {
                    "coin_id": coin_id,
                    "date": row["date"],
                    "open": row["open"],
                    "high": row["high"],
                    "low": row["low"],
                    "close": row["close"],
                    "volume": row["volume"]
                })
        print(f"Inserted/Updated {len(df)} rows for {symbol}")

if __name__ == "__main__":
    update_prices_for_all_coins()