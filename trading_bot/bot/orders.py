"""Order placement service."""

from __future__ import annotations

import logging
from typing import Any

from trading_bot.bot.client import BinanceFuturesClient
from trading_bot.bot.validators import validate_order_inputs


class OrderService:
    """Validates order input before sending it to Binance."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client
        self.logger = logging.getLogger("trading_bot.orders")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity,
        price=None,
        stop_price=None,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        order = validate_order_inputs(symbol, side, order_type, quantity, price, stop_price)
        self.logger.info("Validated order request for %s %s %s", order["symbol"], order["side"], order["type"])

        response = self.client.create_order(
            symbol=order["symbol"],
            side=order["side"],
            order_type=order["type"],
            quantity=order["quantity"],
            price=order.get("price"),
            stop_price=order.get("stopPrice"),
        )
        return order, response

    def place_validated_order(self, order: dict[str, Any]) -> dict[str, Any]:
        """Place an order that has already passed CLI validation."""
        self.logger.info("Placing order request for %s %s %s", order["symbol"], order["side"], order["type"])
        return self.client.create_order(
            symbol=order["symbol"],
            side=order["side"],
            order_type=order["type"],
            quantity=order["quantity"],
            price=order.get("price"),
            stop_price=order.get("stopPrice"),
        )
