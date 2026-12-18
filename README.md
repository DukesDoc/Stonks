# Stock Quote - CLI

A small, dependency-free Python CLI that displays a stock's latest quote,
session change, and 52-week high and low.

```text
$ ./stock AKAM
AKAM (USD)
Company:            Akamai Technologies, Inc.
Latest price:       110.00
Latest session open: 100.00
Change since open:  +10.00%
52-week range (2025-12-19 through 2026-12-17, 250 trading days):
  Low:  80.00
  High: 120.00
Quote time: 2026-12-17 15:30:00 EST
Source: Yahoo Finance; quotes may be delayed.
```

## Requirements

- Python 3
- Internet access

The script uses only the Python standard library.

## Usage

Pass a ticker as an argument:

```bash
./stock AKAM
```

Or run it without an argument to enter one interactively:

```bash
./stock
Stock ticker: AKAM
```

Ticker symbols may include letters, numbers, dots, carets, hyphens, and
equals signs, for example `BRK-B`, `MSFT`, or `^GSPC`.

Positive and negative session changes are green and red in a color-capable
terminal. Set `NO_COLOR=1` to disable terminal colors:

```bash
NO_COLOR=1 ./stock AKAM
```

## Data and errors

Quotes come from Yahoo Finance's unofficial chart endpoint and may be delayed
or unavailable. Invalid symbols and network or data problems are reported
with a non-zero exit status.

## Tests

```bash
python3 -m unittest test_stock_price.py
```

## Author

Dave Dougherty — [DukesDoc](https://github.com/DukesDoc)

## License

This project is licensed under the [MIT License](LICENSE).
