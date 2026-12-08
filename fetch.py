import json
import time
from datetime import date
from pathlib import Path

import pandas as pd
import yfinance as yf
from yfinance import EquityQuery

RAW_DIR = Path("data/raw")

def screen_tickers(query: EquityQuery,
                   sort_field: str = "intradaymarketcap",
                   size: int = 250) -> list[str]:
    """Return up to `size` tickers matching `query`, largest `sort_field` first."""
    res = yf.screen(query, size=size, sortField=sort_field, sortAsc=False)
    return [q["symbol"] for q in res["quotes"]]

def download_panel(tickers: list[str],
                   start: str = "2015-01-01",
                   end: str = "2026-01-01",   # exclusive
                   chunk: int = 50,
                   pause: float = 1.0) -> pd.DataFrame:
    """Long-format panel: one row per (date, ticker). Pre-IPO dates stay as NaN rows."""
    frames = []
    for i in range(0, len(tickers), chunk):
        df = yf.download(tickers[i:i + chunk], start=start, end=end,
                         auto_adjust=False, actions=True, group_by="ticker",
                         threads=True, progress=False)
        frames.append(df.stack(level=0, future_stack=True)
                        .rename_axis(["date", "ticker"])
                        .reset_index())
        time.sleep(pause)  # Yahoo rate-limits bursts

    raw = pd.concat(frames, ignore_index=True)
    raw.columns.name = None
    # snake_case names so SQL never needs quoted identifiers ("Adj Close")
    raw.columns = [c.lower().replace(" ", "_") for c in raw.columns]
    return raw

def fetch_raw(query: EquityQuery,
              extra_tickers: list[str] | None = None,
              save: bool = True,
              **download_kwargs) -> pd.DataFrame:
    """Screen + hand-picked tickers -> raw panel. Saves parquet, ticker list and meta."""
    screened = screen_tickers(query)
    tickers = sorted(set(screened) | set(extra_tickers or []))
    raw = download_panel(tickers, **download_kwargs)

    # tickers that came back with no prices at all (delisted, bad symbol)
    has_data = raw.groupby("ticker")["close"].apply(lambda s: s.notna().any())
    failed = sorted(set(tickers) - set(has_data[has_data].index))

    if save:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        stamp = date.today().isoformat()
        raw.to_parquet(RAW_DIR / f"prices_{stamp}.parquet", index=False)
        pd.Series(tickers, name="ticker").to_csv(RAW_DIR / f"tickers_{stamp}.csv", index=False)
        meta = {
            "downloaded": stamp,
            "yfinance_version": yf.__version__,
            "query": str(query),
            "n_screened": len(screened),
            "extra_tickers": sorted(extra_tickers or []),
            "failed_tickers": failed,
            "download_kwargs": download_kwargs,
        }
        (RAW_DIR / f"meta_{stamp}.json").write_text(json.dumps(meta, indent=2))

    return raw

if __name__ == "__main__":
    q = EquityQuery("and", [
        EquityQuery("eq", ["region", "us"]),
        EquityQuery("is-in", ["exchange", "NMS", "NYQ"]),
        EquityQuery("gt", ["intradaymarketcap", 2e9]),
    ])
    mess = ["AAPL", "TSLA", "NVDA", "AMZN", "GOOGL", "META"]  # + thin names, delisted tries
    panel = fetch_raw(q, extra_tickers=mess)
    print(panel.groupby("ticker")["close"].count().describe())