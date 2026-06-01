"""Configuration settings for the trading bot."""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BINANCE_TESTNET_API_KEY = os.getenv("BINANCE_TESTNET_API_KEY")
BINANCE_TESTNET_API_SECRET = os.getenv("BINANCE_TESTNET_API_SECRET")

if not BINANCE_TESTNET_API_KEY:
    raise ValueError("BINANCE_TESTNET_API_KEY is missing or empty. Please set it in your .env file.")

if not BINANCE_TESTNET_API_SECRET:
    raise ValueError("BINANCE_TESTNET_API_SECRET is missing or empty. Please set it in your .env file.")

