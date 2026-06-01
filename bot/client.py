"""Binance client initialization and handling."""
import time
from binance.client import Client
from bot.config import BINANCE_TESTNET_API_KEY, BINANCE_TESTNET_API_SECRET
from bot.logger import logger


class FuturesTestnetClient(Client):
    """Futures-only testnet client.

    The stock ``Client(testnet=True)`` pings spot testnet (testnet.binance.vision)
    on init. This bot only uses Futures testnet (testnet.binancefuture.com).
    """

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        requests_params: dict | None = None,
    ):
        super(Client, self).__init__(
            api_key=api_key,
            api_secret=api_secret,
            requests_params=requests_params,
            testnet=True,
        )
        self.futures_ping()


def get_testnet_client() -> Client:
    """Initialize and return a Binance Futures Testnet Client."""
    try:
        client = FuturesTestnetClient(
            api_key=BINANCE_TESTNET_API_KEY,
            api_secret=BINANCE_TESTNET_API_SECRET,
        )
        
        # Determine the time offset to fix the "Timestamp ahead of server's time" error
        server_time = client.futures_time()['serverTime']
        local_time = int(time.time() * 1000)
        client.timestamp_offset = server_time - local_time
        
        logger.info(f"Successfully initialized Binance Futures Testnet client. Time offset applied: {client.timestamp_offset}ms")
        return client
    except Exception as e:
        logger.error(f"Failed to initialize Binance Testnet client: {e}")
        raise

