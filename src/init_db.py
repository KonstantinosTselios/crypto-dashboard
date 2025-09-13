import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")
IMAGES_DIR = os.path.join(BASE_DIR, "images")

load_dotenv(dotenv_path=ENV_PATH)

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "crypto")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

CREATE_SCHEMA = """
CREATE SCHEMA IF NOT EXISTS crypto;
"""

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS crypto.coins (
    coin_id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(50) NOT NULL,
    binance_symbol VARCHAR(20) NOT NULL,
    image_url VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS crypto.price_ohlcv (
    coin_id INT REFERENCES crypto.coins(coin_id),
    date DATE NOT NULL,
    open NUMERIC,
    high NUMERIC,
    low NUMERIC,
    close NUMERIC,
    volume NUMERIC,
    PRIMARY KEY (coin_id, date)
);

CREATE TABLE IF NOT EXISTS crypto.indicators_daily (
    coin_id INT REFERENCES crypto.coins(coin_id),
    date DATE NOT NULL,
    ma_7 NUMERIC,
    ma_25 NUMERIC,
    ma_99 NUMERIC,
    rsi_14 NUMERIC,
    volatility_idx NUMERIC,
    ytd_return_pct NUMERIC,
    PRIMARY KEY (coin_id, date)
);
"""

SEED_COINS = f"""
INSERT INTO crypto.coins (symbol, name, binance_symbol, image_url)
VALUES
('BTC', 'Bitcoin', 'BTCUSDT', 'https://konstantinostselios.github.io/crypto-images/images/BTC.png'),
('ETH', 'Ethereum', 'ETHUSDT', 'https://konstantinostselios.github.io/crypto-images/images/ETH.png'),
('BNB', 'BNB', 'BNBUSDT', 'https://konstantinostselios.github.io/crypto-images/images/BNB.png'),
('XRP', 'XRP', 'XRPUSDT', 'https://konstantinostselios.github.io/crypto-images/images/XRP.png'),
('SOL', 'Solana', 'SOLUSDT', 'https://konstantinostselios.github.io/crypto-images/images/SOL.png'),
('ADA', 'Cardano', 'ADAUSDT', 'https://konstantinostselios.github.io/crypto-images/images/ADA.png'),
('DOGE', 'Dogecoin', 'DOGEUSDT', 'https://konstantinostselios.github.io/crypto-images/images/DOGE.png'),
('TON', 'Toncoin', 'TONUSDT', 'https://konstantinostselios.github.io/crypto-images/images/TON.png'),
('TRX', 'TRON', 'TRXUSDT', 'https://konstantinostselios.github.io/crypto-images/images/TRX.png'),
('AVAX', 'Avalanche', 'AVAXUSDT', 'https://konstantinostselios.github.io/crypto-images/images/AVAX.png')
ON CONFLICT (symbol) DO NOTHING;
"""

def init_db():
    with engine.begin() as conn:
        print("Creating schema...")
        conn.execute(text(CREATE_SCHEMA))

        print("Creating tables...")
        conn.execute(text(CREATE_TABLES))

        print("Seeding coins...")
        conn.execute(text(SEED_COINS))

    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()