import logging
import sys  # Import sys module
# Ensure you have the correct import paths
from database_manager import DatabaseManager
from market_data import MarketData  # Ensure you have the correct import paths

# Setup logging
logger = logging.getLogger()
log_format = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
out_hdlr = logging.StreamHandler(sys.stdout)
out_hdlr.setFormatter(log_format)
logger.addHandler(out_hdlr)
logger.setLevel(logging.INFO)

if __name__ == "__main__":
    db = DatabaseManager()
    market = MarketData(db_manager=db)

    order_book = market.get_order_book('XBTAUD')
    crypto_prices = market.get_crypto_data('BTC/AUD')

    db.write_order_book(order_book)
    db.write_crypto_prices(crypto_prices)
    db.close()

    logger.info("done")
