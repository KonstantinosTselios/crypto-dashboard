import fetcher
import indicators

if __name__ == "__main__":
    print("Updating prices for all coins...")
    fetcher.update_prices_for_all_coins()
    
    print("Updating indicators for all coins...")
    indicators.update_indicators()
    
    print("Update completed successfully.")