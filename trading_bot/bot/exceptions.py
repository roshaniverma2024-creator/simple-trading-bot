"""Custom exceptions for the trading bot."""


class TradingBotError(Exception):
    """Base exception for application-level failures."""


class ValidationError(TradingBotError):
    """Raised when CLI or order input is invalid."""


class ConfigurationError(TradingBotError):
    """Raised when required runtime configuration is missing."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an error response."""

    def __init__(self, status_code: int, message: str, payload=None):
        self.status_code = status_code
        self.payload = payload
        super().__init__(f"Binance API error {status_code}: {message}")


class NetworkError(TradingBotError):
    """Raised when the HTTP request cannot be completed."""

