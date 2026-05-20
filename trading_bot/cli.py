"""Command-line interface for the simplified trading bot."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from typing import Any

from trading_bot.bot.client import BinanceFuturesClient, DEFAULT_BASE_URL
from trading_bot.bot.exceptions import TradingBotError
from trading_bot.bot.logging_config import configure_logging
from trading_bot.bot.orders import OrderService
from trading_bot.bot.validators import validate_order_inputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place Binance Futures Testnet USDT-M orders.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        choices=["MARKET", "LIMIT", "STOP", "market", "limit", "stop"],
        help="Order type: MARKET, LIMIT, or STOP",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required for LIMIT and STOP orders")
    parser.add_argument("--stop-price", help="Required for STOP orders")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Path to log file")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Binance Futures Testnet base URL")
    parser.add_argument("--verbose", action="store_true", help="Also print debug logs to the console")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    configure_logging(args.log_file, args.verbose)
    logger = logging.getLogger("trading_bot.cli")

    try:
        order_request = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        client = BinanceFuturesClient(
            api_key=os.getenv("BINANCE_API_KEY"),
            api_secret=os.getenv("BINANCE_API_SECRET"),
            base_url=args.base_url,
        )
        service = OrderService(client)
        order_response = service.place_validated_order(order_request)
    except TradingBotError as exc:
        logger.exception("Order failed")
        print(f"\nFailure: {exc}")
        print(f"See log file for details: {args.log_file}")
        return 1
    except Exception as exc:
        logger.exception("Unexpected application error")
        print(f"\nFailure: Unexpected error: {exc}")
        print(f"See log file for details: {args.log_file}")
        return 1

    print_order_summary(order_request)
    print_order_response(order_response)
    print("\nSuccess: order placed on Binance Futures Testnet.")
    print(f"Log file: {args.log_file}")
    return 0


def print_order_summary(order_request: dict[str, Any]) -> None:
    print("\nOrder request summary")
    print("---------------------")
    for key in ("symbol", "side", "type", "quantity", "price", "stopPrice"):
        if key in order_request:
            print(f"{key}: {order_request[key]}")


def print_order_response(order_response: dict[str, Any]) -> None:
    print("\nOrder response details")
    print("----------------------")
    fields = {
        "orderId": order_response.get("orderId"),
        "status": order_response.get("status"),
        "executedQty": order_response.get("executedQty"),
        "avgPrice": order_response.get("avgPrice"),
        "clientOrderId": order_response.get("clientOrderId"),
        "symbol": order_response.get("symbol"),
        "side": order_response.get("side"),
        "type": order_response.get("type"),
    }
    for key, value in fields.items():
        if value is not None:
            print(f"{key}: {value}")


if __name__ == "__main__":
    sys.exit(main())
