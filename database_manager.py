import sqlite3
import datetime
import json


class DatabaseManager():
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
                timestamp INTEGER
            )
            """)

            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS crypto_prices (
                time INTEGER,
                high REAL,
                low REAL,
                open REAL,
                volumefrom REAL,
                volumeto REAL,
                close REAL,
                conversionType TEXT,
                conversionSymbol TEXT
            )
            """)

    def write_order_book(self, order_book):
        with self.conn:
            for pair, data in order_book.items():
                for ask in data['asks']:
                    timestamp = datetime.datetime.fromtimestamp(
                        int(ask[2])).strftime('%Y-%m-%d %H:%M:%S')
                    self.conn.execute("""
                    INSERT INTO order_book (pair, type, price, amount, timestamp)
                    VALUES (?, 'ask', ?, ?, ?)
                    """, (pair, float(ask[0]), float(ask[1]), timestamp))
                for bid in data['bids']:
                    timestamp = datetime.datetime.fromtimestamp(
                        int(bid[2])).strftime('%Y-%m-%d %H:%M:%S')
                    self.conn.execute("""
                    INSERT INTO order_book (pair, type, price, amount, timestamp)
                    VALUES (?, 'bid', ?, ?, ?)
                    """, (pair, float(bid[0]), float(bid[1]), timestamp))

    def write_crypto_prices(self, crypto_prices):
        with self.conn:
            for price in crypto_prices:
                timestamp = datetime.datetime.fromtimestamp(
                    price["time"]).strftime('%Y-%m-%d %H:%M:%S')
                self.conn.execute("""
                INSERT INTO crypto_prices (time, high, low, open, volumefrom, volumeto, close, conversionType, conversionSymbol)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (timestamp, price["high"], price["low"], price["open"], price["volumefrom"], price["volumeto"], price["close"], price["conversionType"], price["conversionSymbol"]))

    def close(self):
        self.conn.close()
