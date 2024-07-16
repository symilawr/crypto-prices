import logging
import sys
import threading
import time

from database_manager import DatabaseManager
from market_data import MarketData

# Setup logging
logger = logging.getLogger()
log_format = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
out_hdlr = logging.StreamHandler(sys.stdout)
out_hdlr.setFormatter(log_format)
logger.addHandler(out_hdlr)
logger.setLevel(logging.INFO)

def run_order_book_periodically(market, pair, count, interval):
    while True:
        order_book = market.get_order_book(pair, count)
        logger.info(f"Order book data: {order_book}")
        market.db_manager.write_order_book(order_book)  # Write to database
        time.sleep(interval)

def run_crypto_data_periodically(market, pair, interval):
    while True:
        crypto_data = market.get_crypto_data(pair)
        logger.info(f"Crypto data: {crypto_data}")
        market.db_manager.write_crypto_prices(crypto_data)  # Write to database
        market.db_manager.remove_duplicates()  # Remove duplicates
        time.sleep(interval)

if __name__ == "__main__":
    db = DatabaseManager()  # Replace with your actual DatabaseManager initialization
    market = MarketData(db_manager=db)

    # Start the order book thread to run every 5 seconds
    order_book_thread = threading.Thread(target=run_order_book_periodically, args=(market, 'XBTAUD', 15, 5))
    order_book_thread.start()

    # Start the crypto data thread to run every minute
    crypto_data_thread = threading.Thread(target=run_crypto_data_periodically, args=(market, 'BTC/AUD', 300))
    crypto_data_thread.start()
