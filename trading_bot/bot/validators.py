"""Input validation helpers for order placement."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re

from trading_bot.bot.exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def normalize_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(value):
        raise ValidationError("symbol must be 5-20 uppercase letters/numbers, e.g. BTCUSDT")
    return value


def normalize_side(side: str) -> str:
    value = side.strip().upper()
    if value not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL")
    return value


def normalize_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValidationError("order type must be MARKET, LIMIT, or STOP")
    return value


def positive_decimal(value, field_name: str) -> str:
    if value is None:
        raise ValidationError(f"{field_name} is required")

    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid decimal number") from None

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than zero")

    return format(parsed.normalize(), "f")


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
) -> dict:
    normalized_type = normalize_order_type(order_type)
    validated = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_type,
        "quantity": positive_decimal(quantity, "quantity"),
    }

    if normalized_type == "LIMIT":
        validated["price"] = positive_decimal(price, "price")

    if normalized_type == "STOP":
        validated["price"] = positive_decimal(price, "price")
        validated["stopPrice"] = positive_decimal(stop_price, "stop price")

    return validated

