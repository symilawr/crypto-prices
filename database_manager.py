import sqlite3
import datetime
import logging
import sys

# Setup logging
logger = logging.getLogger()
log_format = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
out_hdlr = logging.StreamHandler(sys.stdout)
out_hdlr.setFormatter(log_format)
logger.addHandler(out_hdlr)
logger.setLevel(logging.INFO)


class DatabaseManager:
    def __init__(self, db_name="crypto_data.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name)
        self.create_tables()

    def create_tables(self):
        with self.conn:
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS order_book (
                pair TEXT,
                type TEXT,
                price REAL,
                amount REAL,
                timestamp TEXT
            )
            """)

            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS crypto_prices (
                time TEXT,
                pair TEXT,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volumefrom REAL,
                volumeto REAL
            )
            """)

    def write_order_book(self, order_book):
        num_inserted = 0
        with self.conn:
            for pair, data in order_book.items():
                for ask in data['asks']:
                    timestamp = datetime.datetime.fromtimestamp(
                        int(ask[2])).strftime('%Y-%m-%d %H:%M:%S')
                    self.conn.execute("""
                    INSERT INTO order_book (pair, type, price, amount, timestamp)
                    VALUES (?, 'ask', ?, ?, ?)
                    """, (pair, float(ask[0]), float(ask[1]), timestamp))
                    num_inserted += 1
                for bid in data['bids']:
                    timestamp = datetime.datetime.fromtimestamp(
                        int(bid[2])).strftime('%Y-%m-%d %H:%M:%S')
                    self.conn.execute("""
                    INSERT INTO order_book (pair, type, price, amount, timestamp)
                    VALUES (?, 'bid', ?, ?, ?)
                    """, (pair, float(bid[0]), float(bid[1]), timestamp))
                    num_inserted += 1
        logger.info(f"Inserted {num_inserted} records into order_book table.")

    def write_crypto_prices(self, crypto_prices):
        num_inserted = 0
        with self.conn:
            for price in crypto_prices:
                timestamp = price["time"]
                self.conn.execute("""
                INSERT INTO crypto_prices (time, pair, open, high, low, close, volumefrom, volumeto)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (timestamp, price["pair"], price["open"], price["high"], price["low"], price["close"], price["volumefrom"], price["volumeto"]))
                num_inserted += 1
        logger.info(
            f"Inserted {num_inserted} records into crypto_prices table.")

    def get_latest_time(self, pair: str) -> int:
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT MAX(time) FROM crypto_prices WHERE pair=?
        """, (pair,))
        result = cursor.fetchone()
        if result[0]:
            return int(datetime.datetime.strptime(result[0], '%Y-%m-%d %H:%M:%S').timestamp())
        else:
            return None

    def record_exists(self, table: str, time: str, pair: str) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            f"SELECT 1 FROM {table} WHERE time = ? AND pair = ?", (time, pair))
        return cursor.fetchone() is not None

    def close(self):
        self.conn.close()
