import logging
import sys
from market_data import MarketData
import pandas as pd
from database_manager import DatabaseManager

db = DatabaseManager()
market = MarketData()
logger = logging.getLogger()
log_format = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
out_hdlr = logging.StreamHandler(sys.stdout)
out_hdlr.setFormatter(log_format)
logger.addHandler(out_hdlr)
logger.setLevel(logging.INFO)

if __name__ == "__main__":
    # Assuming market and db are already instantiated somewhere in your code
    order_book = market.get_order_book('XBTAUD')
    crypto_prices = market.get_crypto_data(
        'BTC/AUD')  # Adjusted to standard pair format

    db.write_order_book(order_book)
    db.write_crypto_prices(crypto_prices)
    db.close()
    print("done")
