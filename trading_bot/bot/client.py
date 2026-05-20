"""Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

from trading_bot.bot.exceptions import BinanceAPIError, ConfigurationError, NetworkError


DEFAULT_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """Small wrapper around the Binance USDT-M Futures REST API."""

    def __init__(
        self,
        api_key: str | None,
        api_secret: str | None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 10,
        recv_window: int = 5000,
    ) -> None:
        if not api_key or not api_secret:
            raise ConfigurationError(
                "BINANCE_API_KEY and BINANCE_API_SECRET environment variables are required"
            )

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.recv_window = recv_window
        self.session = requests.Session()
        self.logger = logging.getLogger("trading_bot.api")

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        stop_price: str | None = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """Create a MARKET, LIMIT, or STOP order."""
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }

        if order_type in {"LIMIT", "STOP"}:
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP":
            params["stopPrice"] = stop_price

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        request_params = {key: value for key, value in (params or {}).items() if value is not None}

        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            request_params["recvWindow"] = self.recv_window
            query_string = urlencode(request_params)
            request_params["signature"] = hmac.new(
                self.api_secret,
                query_string.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()

        headers = {"X-MBX-APIKEY": self.api_key}
        self._log_request(method, url, request_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=request_params,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure while calling Binance")
            raise NetworkError(f"Network failure while calling Binance: {exc}") from exc

        payload = self._parse_response(response)
        self.logger.debug(
            "API response: %s",
            json.dumps({"status_code": response.status_code, "body": payload}, default=str),
        )

        if not response.ok:
            message = payload.get("msg", response.text) if isinstance(payload, dict) else response.text
            raise BinanceAPIError(response.status_code, message, payload)

        return payload

    def _parse_response(self, response: requests.Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}
        return payload

    def _log_request(self, method: str, url: str, params: dict[str, Any]) -> None:
        safe_params = {
            key: ("***" if key == "signature" else value)
            for key, value in params.items()
        }
        self.logger.debug(
            "API request: %s",
            json.dumps({"method": method, "url": url, "params": safe_params}, default=str),
        )

