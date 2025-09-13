import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH)

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "crypto")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values("date").copy()
    
    df["date"] = pd.to_datetime(df["date"]).dt.date

    df["ma_7"] = df["close"].rolling(7).mean()
    df["ma_25"] = df["close"].rolling(25).mean()
    df["ma_99"] = df["close"].rolling(99).mean()

    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    df["rsi_14"] = 100 - (100 / (1 + rs))

    df["returns"] = df["close"].pct_change()
    df["volatility_idx"] = df["returns"].rolling(14).std()

    df["ytd_return_pct"] = None
    for year in df["date"].apply(lambda x: x.year).unique():
        year_mask = df["date"].apply(lambda x: x.year) == year
        df_year = df.loc[year_mask]
        if not df_year.empty:
            start_price = df_year["close"].iloc[0]
            df.loc[year_mask, "ytd_return_pct"] = (df_year["close"] - start_price) / start_price * 100

    df = df.replace({np.nan: None})

    df_out = df[["date", "ma_7", "ma_25", "ma_99", "rsi_14", "volatility_idx", "ytd_return_pct"]]
    return df_out

def update_indicators():
    with engine.begin() as conn:
        coins = conn.execute(text("SELECT coin_id FROM crypto.coins WHERE is_active")).fetchall()
        coins = [c[0] for c in coins]

        for coin_id in coins:
            print(f"Processing indicators for coin_id={coin_id}...")

            df = pd.read_sql(
                text("SELECT date, close FROM crypto.price_ohlcv WHERE coin_id=:coin_id ORDER BY date"),
                conn,
                params={"coin_id": coin_id}
            )

            if df.empty:
                print(f"No data for coin_id={coin_id}, skipping...")
                continue

            df_ind = compute_indicators(df)

            for _, row in df_ind.iterrows():
                stmt = text("""
                    INSERT INTO crypto.indicators_daily (
                        coin_id, date, ma_7, ma_25, ma_99, rsi_14, volatility_idx, ytd_return_pct
                    ) VALUES (
                        :coin_id, :date, :ma_7, :ma_25, :ma_99, :rsi_14, :volatility_idx, :ytd_return_pct
                    )
                    ON CONFLICT (coin_id, date)
                    DO UPDATE SET
                        ma_7 = EXCLUDED.ma_7,
                        ma_25 = EXCLUDED.ma_25,
                        ma_99 = EXCLUDED.ma_99,
                        rsi_14 = EXCLUDED.rsi_14,
                        volatility_idx = EXCLUDED.volatility_idx,
                        ytd_return_pct = EXCLUDED.ytd_return_pct;
                """)
                conn.execute(stmt, {
                    "coin_id": coin_id,
                    "date": row["date"],
                    "ma_7": row["ma_7"],
                    "ma_25": row["ma_25"],
                    "ma_99": row["ma_99"],
                    "rsi_14": row["rsi_14"],
                    "volatility_idx": row["volatility_idx"],
                    "ytd_return_pct": row["ytd_return_pct"]
                })

    print("Indicators updated successfully.")

if __name__ == "__main__":
    update_indicators()

