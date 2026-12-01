# -*- coding: utf-8 -*-
"""
export_daily.py - Freeze daily bars from MetaTrader 5 into CSV
gold-brent | Magdalena Montoya

    python export_daily.py
    python export_daily.py --days 1000

Writes one CSV per instrument into this folder: daily_<SYMBOL>.csv

WHY DAILY AND NOT TICKS
  The Brent-WTI spread reverts with a half-life of about 13 days, so a trade
  holds for weeks. Tick data answers questions about the next few minutes and
  is the wrong resolution here. Sixty days of ticks is 30 MB that this study
  would never read.

WHY A FILE AND NOT A LIVE FEED
  MetaTrader 5 runs on Windows only. With a frozen file the study runs on a
  Mac, in Colab, or on a reviewer's laptop. More importantly, two runs of the
  same study give the same answer, which is not true of anything that reads a
  live feed.

WHAT IS IN THE FILE
  Date, OHLC and tick volume. No account data, no positions, no balances.
  This file is safe to commit to a public repository, and committing it is
  what makes the study reproducible by someone else.
"""

import os
import sys
import glob
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = 800

# Each instrument with the names a broker might give it. Pepperstone calls
# Brent "SpotBrent" and WTI "SpotCrude"; other brokers use UKOIL and USOIL.
WANTED = [
    ("BRENT", ["SpotBrent", "UKOIL", "BRENT"]),
    ("WTI",   ["SpotCrude", "USOIL", "WTIUSD", "WTI", "CRUDE"]),
    ("GOLD",  ["XAUUSD", "GOLD"]),
]


def connect(mt5):
    if mt5.initialize():
        return True
    paths = glob.glob(r"C:\Program Files\*\terminal64.exe")
    paths += glob.glob(os.path.expanduser(
        r"~\AppData\Roaming\MetaQuotes\Terminal\*\terminal64.exe"))
    for p in paths:
        if mt5.initialize(path=p):
            return True
    return False


def resolve(mt5, keys, names):
    """Exact name first, then prefix, then substring. Order matters: a bare
    substring search hands BTCUSD to BTCUSDT before it ever tries the clean
    name."""
    upper = [(n, n.upper()) for n in names]
    for k in keys:
        ku = k.upper()
        for n, u in upper:
            if u == ku:
                return n
        for n, u in upper:
            if u.startswith(ku):
                return n
        for n, u in upper:
            if ku in u:
                return n
    return None


def main():
    import pandas as pd
    import MetaTrader5 as mt5

    days = DAYS
    if "--days" in sys.argv:
        days = int(sys.argv[sys.argv.index("--days") + 1])

    if not connect(mt5):
        raise SystemExit("Cannot reach MetaTrader 5. Open the terminal and retry.")

    all_names = [s.name for s in (mt5.symbols_get() or [])]
    print("broker lists %d symbols" % len(all_names))
    print("requesting %d daily bars per instrument\n" % days)

    missing = []
    for label, keys in WANTED:
        sym = resolve(mt5, keys, all_names)
        if sym is None:
            print("  %-6s NOT FOUND  (tried: %s)" % (label, ", ".join(keys)))
            missing.append(label)
            continue

        mt5.symbol_select(sym, True)
        rates = mt5.copy_rates_from_pos(sym, mt5.TIMEFRAME_D1, 0, days)
        if rates is None or len(rates) == 0:
            print("  %-6s %-12s no data returned" % (label, sym))
            missing.append(label)
            continue

        d = pd.DataFrame(rates)
        d["date"] = pd.to_datetime(d["time"], unit="s").dt.date
        d = d[["date", "open", "high", "low", "close", "tick_volume"]]
        d = d[d["close"] > 0].reset_index(drop=True)

        path = os.path.join(HERE, "daily_%s.csv" % label)
        d.to_csv(path, index=False)

        print("  %-6s %-12s %4d bars   %s to %s" % (
            label, sym, len(d), d["date"].iloc[0], d["date"].iloc[-1]))

    mt5.shutdown()

    print()
    if missing:
        print("Missing: %s" % ", ".join(missing))
        print("Check what your broker calls them in Market Watch and add the")
        print("name to WANTED at the top of this file.")
    else:
        print("All three exported. These CSVs carry no account data and belong")
        print("in the repository: they are what makes the study reproducible.")


if __name__ == "__main__":
    main()
