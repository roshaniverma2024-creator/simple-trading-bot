# Simplified Trading Bot

A small Python CLI app for placing orders on Binance Futures Testnet (USDT-M).

The app uses direct REST calls against:

```text
https://testnet.binancefuture.com
```

## Features

- Place `MARKET` and `LIMIT` orders on Binance Futures Testnet
- Supports both `BUY` and `SELL`
- Bonus order type: `STOP` stop-limit order
- CLI validation for symbol, side, order type, quantity, price, and stop price
- Structured client/API layer and command layer
- Logs API requests, responses, and errors to `logs/trading_bot.log`
- Masks request signatures in logs

## Project Structure

```text
trading_bot/
  bot/
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  cli.py
logs/
  sample_market_order.log
  sample_limit_order.log
requirements.txt
.env.example
```

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Register for Binance Futures Testnet and generate API credentials.

4. Set your credentials in the current PowerShell session:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

You can also copy the names from `.env.example`, but this app reads environment variables directly and does not load `.env` automatically.

## Run Examples

Place a market buy order:

```powershell
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

The package also supports:

```powershell
python -m trading_bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Place a limit sell order:

```powershell
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

Place a stop-limit sell order:

```powershell
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 --price 89000 --stop-price 89500
```

Use a custom log file:

```powershell
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
```

## Output

The CLI prints:

- order request summary
- response fields including `orderId`, `status`, `executedQty`, and `avgPrice` when available
- success or failure message
- log file location

## Logs

Runtime logs are written to:

```text
logs/trading_bot.log
```

Included sample logs:

- `logs/sample_market_order.log`
- `logs/sample_limit_order.log`

These sample files show the expected log format without exposing real credentials or account data. After you run real testnet orders, keep the generated log files if your submission requires actual order evidence.

## Assumptions

- This project is for Binance Futures Testnet only.
- Credentials are read from `BINANCE_API_KEY` and `BINANCE_API_SECRET`.
- `LIMIT` and `STOP` orders use `GTC` time-in-force.
- Quantity and price precision must still satisfy Binance symbol rules. If Binance rejects precision or minimum notional values, the API error will be shown and logged.
