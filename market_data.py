import requests
import json
import time
import logging
import sys

logger = logging.getLogger()
log_format = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
out_hdlr = logging.StreamHandler(sys.stdout)
out_hdlr.setFormatter(log_format)
logger.addHandler(out_hdlr)
logger.setLevel(logging.INFO)


class MarketData:
    base_url = "https://api.kraken.com/0/public/"
    base_headers = {
        'Accept': 'application/json'
    }

    def __init__(self) -> None:
        self.api_key = 'dfe6eedee9a82f831aa4e5d25965658c58e537a3c242ed93c1a563f92bf59d2f'
        self.url = "https://min-api.cryptocompare.com/data/v2/histominute"
        self.limit = 2000  # Maximum limit per request
        self.fsym = 'BTC'
        self.tsym = 'AUD'

        self.session = requests.Session()
        self.session.headers.update(self.base_headers)

    @classmethod
    def _generate_request_body(cls, endpoint: str, **kwargs: dict) -> tuple:
        """Returns the URL and headers for a given endpoint."""
        url = f"{cls.base_url}{endpoint}"
        headers = cls.base_headers.copy()
        headers.update(kwargs)
        return url, headers

    def get_order_book(self, pair: str, count: int = 15) -> dict:
        url, headers = self._generate_request_body(
            f"Depth?pair={pair}&count={count}")

        response = self.session.get(url, headers=headers)

        if response.status_code == 200:
            response_json = response.json()
            if 'result' in response_json:
                order_book = response_json['result']
                num_inserted = self.write_order_book_to_db(order_book)
                logger.info(
                    f"Inserted {num_inserted} records into order_book table.")
                return order_book
            else:
                logger.warning(
                    "Failed to retrieve order book: 'result' not in response")
        else:
            logger.error(
                f"Failed to retrieve order book: {response.status_code}")

        return {}

    def write_order_book_to_db(self, order_book: dict) -> int:
        num_inserted = 0
        # Assuming database write logic here
        # Example: inserting order_book data into SQLite or other database
        for pair, data in order_book.items():
            for ask in data['asks']:
                # Insert logic
                num_inserted += 1
            for bid in data['bids']:
                # Insert logic
                num_inserted += 1
        return num_inserted

    def get_crypto_data(self, pair: str) -> list:
        all_data = []
        to_ts = None  # To timestamp parameter to get the next batch of data

        try:
            fsym, tsym = pair.split('/')
        except ValueError:
            logger.error(
                f"Invalid pair format: {pair}. Expected format is 'BTC/AUD'")
            return all_data

        while True:
            params = {
                'fsym': fsym,
                'tsym': tsym,
                'limit': self.limit,
                'api_key': self.api_key
            }
            if to_ts:
                params['toTs'] = to_ts

            url = self.url
            logger.info(f"Fetching data from {url} with parameters: {params}")

            response = requests.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                fetched_data = data['Data']['Data']

                for item in fetched_data:
                    # Append the pair to each data item
                    item['pair'] = pair

                num_inserted = self.write_crypto_data_to_db(fetched_data)
                logger.info(
                    f"Inserted {num_inserted} records into crypto_prices table.")

                all_data.extend(fetched_data)

                if len(fetched_data) < self.limit:
                    # If we received less data than the limit, we've reached the end
                    break

                # Set the toTs parameter to the timestamp of the oldest data point minus one
                to_ts = fetched_data[0]['time'] - 1
            else:
                logger.error(
                    f"Failed to retrieve crypto data: {response.status_code}")
                response.raise_for_status()

            # Pause to respect rate limits
            time.sleep(1)

        return all_data

    def write_crypto_data_to_db(self, crypto_data: list) -> int:
        num_inserted = 0
        # Assuming database write logic here
        # Example: inserting crypto_data into SQLite or other database
        for item in crypto_data:
            # Insert logic
            num_inserted += 1
        return num_inserted
