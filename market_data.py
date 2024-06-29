import requests
import time
import logging
import sys  # Import sys module
import datetime

logger = logging.getLogger()
log_format = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
out_hdlr = logging.StreamHandler(sys.stdout)
out_hdlr.setFormatter(log_format)
logger.addHandler(out_hdlr)
logger.setLevel(logging.INFO)


class MarketData:
    base_url = "https://min-api.cryptocompare.com/data/v2/histominute"
    base_headers = {
        'Accept': 'application/json'
    }

    def __init__(self, db_manager, fsym='BTC', tsym='AUD') -> None:
        self.db_manager = db_manager
        self.api_key = 'dfe6eedee9a82f831aa4e5d25965658c58e537a3c242ed93c1a563f92bf59d2f'
        self.limit = 2000  # Maximum limit per request
        self.fsym = fsym
        self.tsym = tsym

        self.session = requests.Session()
        self.session.headers.update(self.base_headers)

    def get_crypto_data(self, pair: str) -> list:
        all_data = []
        latest_time = self.db_manager.get_latest_time(
            pair.replace('/', ''))  # Use the latest time from the database

        if latest_time:
            to_ts = latest_time
        else:
            to_ts = None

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

            url = self.base_url
            logger.info(f"Fetching data from {url} with parameters: {params}")

            response = requests.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                fetched_data = data['Data']['Data']

                for item in fetched_data:
                    # Convert time to datetime and format it
                    item_time = datetime.datetime.fromtimestamp(
                        item['time']).strftime('%Y-%m-%d %H:%M:%S')
                    # Append the pair and formatted time to each data item
                    item['pair'] = pair
                    item['time'] = item_time
                    # Check if the record already exists
                    if not self.db_manager.record_exists('crypto_prices', item_time, pair):
                        all_data.append(item)

                if len(fetched_data) < self.limit:
                    # If we received less data than the limit, we've reached the end
                    break

                # Set the toTs parameter to the timestamp of the oldest data point minus one
                to_ts = fetched_data[-1]['time'] - 1
                to_ts = int(to_ts)  # Convert to integer timestamp
            else:
                response.raise_for_status()

            # Pause to respect rate limits
            time.sleep(1)

        return all_data

    def _generate_request_body(self, endpoint: str, **kwargs: dict) -> tuple:
        """Returns the URL and headers for a given endpoint."""
        url = f"https://api.kraken.com/0/public/{endpoint}"
        headers = self.base_headers.copy()
        headers.update(kwargs)
        return url, headers

    def get_system_status(self) -> None:
        url, headers = self._generate_request_body("SystemStatus")

        response = self.session.get(url, headers=headers)

        if response.status_code == 200:
            self.system_status = response.json()
        else:
            logger.error(
                f"Failed to retrieve system status: {response.status_code}")

    def get_order_book(self, pair: str, count: int = 15) -> dict:
        url, headers = self._generate_request_body(
            f"Depth?pair={pair}&count={count}")

        response = self.session.get(url, headers=headers)

        if response.status_code == 200:
            response_json = response.json()
            if 'result' in response_json:
                return response_json['result']
            else:
                logger.error(
                    "Failed to retrieve order book: 'result' not in response")
                logger.error(f"Response content: {response_json}")
        else:
            logger.error(
                f"Failed to retrieve order book: {response.status_code}")

        return {}
