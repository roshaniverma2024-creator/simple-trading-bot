"""Allow `python -m trading_bot` to run the CLI."""

from trading_bot.cli import main


if __name__ == "__main__":
    raise SystemExit(main())

