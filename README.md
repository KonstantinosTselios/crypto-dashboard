# Crypto Dashboard - Data Engineering Project

A complete ETL pipeline that fetches cryptocurrency data from Binance API, calculates technical indicators, and visualizes them in Power BI.

## Screenshots

### Dashboard Overview
![Dashboard Overview](https://konstantinostselios.github.io/crypto-images/images/FirstPage.png)

### YTD Performance Analysis  
![YTD Performance](https://konstantinostselios.github.io/crypto-images/images/SecondPage.png)

## Features
- Data fetching from Binance API
- Technical indicators calculation (MA, RSI, Volatility)
- PostgreSQL data storage
- Interactive Power BI dashboard
- Update system

## Tech Stack
- **Python** - ETL pipeline
- **PostgreSQL** - Data storage
- **Power BI** - Data visualization
- **Binance API** - Data source
- **SQLAlchemy** - Database ORM

## Project Structure

   crypto/
   ├── dashboards/
   │   └── Crypto.pbix
   ├── scripts/
   │   └── crypto.bat
   ├── src/
   │   ├── init_db.py
   │   ├── fetcher.py
   │   ├── indicators.py
   │   └── update.py
   ├── .env.example
   ├── requirements.txt
   └── README.md

## Setup Instructions

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Power BI Desktop

### Installation
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Create PostgreSQL database named `crypto`
4. Copy `.env.example` to `.env` and fill in your database credentials
5. Setup: Open Folder `scripts` and run `crypto.bat` (choose option 1)

### Power BI Setup
1. Open `dashboards/Crypto.pbix` in Power BI Desktop
2. When prompted, update the data source connection:
  - **Server:** localhost:5432 (or your DB_HOST:DB_PORT)  
  - **Database:** crypto
  - Enter your PostgreSQL credentials
3. **Home → Refresh** to load your data

### Daily Updates
1. Run `crypto.bat` (choose option 2) to fetch new data
2. In Power BI Desktop: **Home → Refresh** to update dashboard

## Database Schema
- **coins** - Cryptocurrency metadata
- **price_ohlcv** - Daily OHLCV data
- **indicators_daily** - Technical indicators

## Key Technical Features
- Incremental data loading
- API rate limiting handling
- Database upserts for data consistency
- Custom DAX measures for cross-filtering