# Mini Project 1 — Clean Daily Returns (48hr plan)

Dec 7, 2026 · @Austen Couvertier

Project 1 is about 8 hours of work over 48 hours. It ends in a public `messy-data/` folder, a decision log with numbers, one headline plot and a LinkedIn draft. It answers one question: *what has to be true of a daily price panel before its returns can be trusted, and how much does each skipped step distort volatility and drawdown?*

The original plan holds, with three corrections about the data source. Yahoo's `Close` is already split-adjusted, delisted names mostly can't be downloaded, and FB history appears only under META. The fixes below change the work inside blocks 2 and 4, not the time budget.

## Fixes to the plan before you start

Free Yahoo data is cleaner and less complete than the plan assumes. Make these changes before block 2, and write each one into the README as a limitation. They are findings too.

| Issue | Plan assumed | What's actually true | Fix |
| --- | --- | --- | --- |
| Unadjusted close | `Close` is raw | Yahoo's `Close` is adjusted for splits; `Adj Close` adds dividends ([Yahoo help](https://help.yahoo.com/kb/SLN28256.html), [Gow note](https://iangow.github.io/notes/published/yahoo-returns.html)). Raw split jumps never appear | Rebuild a true unadjusted close: `close_unadj[t] = Close[t] × product of split ratios after t`, using the `Stock Splits` column. Label it *derived* in the README. Block 4 detects splits from this series without looking at the column, then checks against it |
| `auto_adjust` default | Download gives both columns | `yf.download` now defaults to `auto_adjust=True`, which drops `Adj Close` | Always pass `auto_adjust=False, actions=True`. Record the yfinance version in the README |
| Delisted names | One delisted or acquired ticker in the sample | Yahoo usually returns "possibly delisted; no price data found" | Try 2–3 candidates in block 2, capped at 15 minutes. Log the failures. Free data is survivor-only, which becomes a lesson for the post. The survivorship stretch becomes a written limitation |
| FB → META | A ticker change shows up in the data | Yahoo files the whole history under META | Keep META. Add one README paragraph: vendors key on the current ticker, and real pipelines use a permanent ID (e.g. CRSP PERMNO) |
| Rate limits | — | Yahoo throttles bursts (`YFRateLimitError`) | One batched call or a loop with `sleep(1)`. Download once, cache to parquet, never re-pull during cleaning |
| Thin small caps | Named from memory | — | Pick 2–3 low-volume names that still trade. Confirm they're thin with median daily volume in block 3 |

## Deliverables

Nine items count as done. Tick them off as they land.

- [ ] `messy-data/README.md`: the question, ticker table with each name's role, data-source limitations, decision log, summary, headline plot
- [ ] `requirements.txt` with pinned versions (pandas, numpy, yfinance, pyarrow, matplotlib, pandas\_market\_calendars)
- [ ] `data/raw/prices_<download-date>.parquet` plus `data/raw/meta.json` (download timestamp, yfinance version, tickers that failed). Never edited
- [ ] `01_explore.ipynb`: profiling table, split detection, the one-stock split plot, planted-error test
- [ ] `clean.py`: five functions, each returning data plus a flags column, with the missing-data policy in docstrings
- [ ] Data-quality table (one row per ticker) and the planted-error table (5 rows), both in the notebook
- [ ] Decision log: one row per rule, with before/after annualised vol and max drawdown
- [ ] `figures/vol_raw_vs_clean.png`: the headline plot
- [ ] `data/clean/panel.parquet` (long format: date, ticker, close, adj\_close, ret, flags) for Project 2, plus a LinkedIn draft of 150–250 words in `post_draft.md`

## Block-by-block plan

Eight blocks, about 7.5 hours of work plus a 1–2 hour buffer. Each block ends on a saved file, so a low-energy session can stop at any block boundary.

| # | Block | When | Time | Ends with |
| --- | --- | --- | --- | --- |
| 1 | Set up and scope | Day 1 | 40 min | README stub, environment imports cleanly |
| 2 | Pull raw data | Day 1 | 45 min | Raw parquet + meta.json, row counts per ticker |
| 3 | Profile the mess | Day 1 | 75 min | Data-quality table, three surprises written down |
| 4 | Corporate actions | Day 1 eve / Day 2 am | 60 min | Split table, one raw-vs-adjusted plot, vol with and without |
| 5 | Cleaning functions | Day 2 am | 90 min | `clean.py` runs end to end, flag counts printed |
| 6 | Known-answer test | Day 2 am | 45 min | Planted-error table, 5 of 5 or misses explained |
| 7 | Decision log | Day 2 pm | 45 min | Every rule has a row with numbers |
| 8 | Plot and write-up | Day 2 pm | 60 min | Plot, README summary, post draft, `panel.parquet` |

### 1. Set up and scope (40 min)

1. Create `messy-data/` with `data/raw/`, `data/clean/`, `figures/`. Make a venv and pin versions in `requirements.txt`.
2. Pick about 25 tickers and give each a role: **split** (AAPL, TSLA, NVDA, AMZN, GOOGL), **renamed** (META), **delisted attempt** (2–3 tries), **thin** (2–3 small caps), **controls** (SPY plus a few steady large caps with no splits in 2015–2025, confirmed in block 4).
3. Write the question and the ticker/role table into the README.

### 2. Pull raw data (45 min)

1. `yf.download(tickers, start="2015-01-01", end="2026-01-01", auto_adjust=False, actions=True, group_by="ticker")`. The `end` date is exclusive.
2. Reshape to long format: date, ticker, open, high, low, close, adj\_close, volume, dividends, splits.
3. Save to `data/raw/prices_<YYYY-MM-DD>.parquet`. Write `meta.json` with the timestamp, yfinance version and failed tickers.
4. Print row counts per ticker. Expect about 2,515 for a name that traded the whole span.

### 3. Profile the mess (75 min)

Write one `profile(df)` function that returns one row per ticker with these columns:

- first and last valid date, number of rows
- missing closes; NYSE sessions missing (from `pandas_market_calendars.get_calendar("NYSE").valid_days(...)`); extra dates not on the calendar
- zero or negative prices; zero-volume days; median daily volume
- longest stale run (identical closes) and the count of runs of 5 or more days
- days with an absolute return above 25% (on `close` and on `close_unadj` separately)

Write down three things that surprised you before moving on.

### 4. Corporate actions (60 min)

1. Build `close_unadj` (see Fixes). Compute the ratio `close_unadj[t] / close_unadj[t-1]`.
2. Flag days where the ratio is within 2% of 1/k for k in {2, 3, 4, 5, 10, 15, 20}. Compare the flagged dates with the `splits` column. Log any mismatch.
3. For one stock, plot raw vs adjusted daily log returns. Compute annualised vol as std(daily log return) × √252, and max drawdown, both ways.
4. Predict before you compute. One 20:1 split in about 2,500 days adds about (ln 20)² × 252 / 2,500 ≈ 0.9 to annual variance. For a stock near 33% vol, that is roughly 100% vol, the 3× in the post hook. AMZN or GOOGL (both 20:1 in 2022) are the cleanest demo. The drawdown on the raw series will read about −95%.

### 5. Cleaning functions (90 min)

Each function takes the long panel and returns it with a `flags` column added to (a set of string codes). Nothing is dropped inside these functions.

- `align_to_calendar(df, cal="NYSE")`: reindex each ticker to NYSE sessions between its first and last valid date; flag `MISSING_SESSION`, drop non-sessions with flag `OFF_CALENDAR`.
- `flag_stale(df, n=5)`: flag runs of n or more identical closes as `STALE`.
- `flag_outliers(df, window=63, z=6)`: modified z-score of returns, 0.6745 × (r − rolling median) / rolling MAD; flag `OUTLIER` above z. Start at 6, not the textbook 3.5, because returns have fat tails. Tune it in block 6.
- `adjust_splits(df)`: rebuild the split-adjusted series from your detected splits; flag `SPLIT_ADJ` on split dates.
- `apply_missing_policy(df, max_ffill=3, max_missing=0.05)`: forward-fill prices for at most 3 sessions (flag `FFILL`); never forward-fill returns; mark a ticker `DROP_TICKER` if more than 5% of sessions are missing. Put this policy in the docstring.

The only drop happens in one final `finalize()` step, which also prints a row reconciliation.

### 6. Known-answer test (45 min)

Copy one clean control series and plant five errors at known dates: a fake 2:1 split, a 10-day stale run, a 10× fat-finger print, a missing week, a negative price. Run the full pipeline. Record the result in a table (planted error · date · caught? · by which function · false positives nearby). If one is missed, write why before you fix it. The miss is worth a line in the post.

### 7. Decision log (45 min)

One row per rule, in the README:

| Issue | How detected | Rule applied | Rows / tickers affected | Ann. vol before → after | Max DD before → after |
| --- | --- | --- | --- | --- | --- |
| Unadjusted split | Ratio near 1/k | Adjust by detected ratio | e.g. 7 splits, 5 tickers | (fill) | (fill) |

Use at least one affected ticker per row for the before/after numbers.

### 8. Headline plot and write-up (60 min)

1. Plot a dumbbell chart: one row per ticker, a dot for raw vol and a dot for cleaned vol joined by a line, sorted by the gap. With 25 tickers, it reads more cleanly than grouped bars. Use a log x-axis if the split names squash everything else.
2. Finish the README summary in 3–4 sentences.
3. Draft the post: a hook ("one unadjusted split made a stock look 3× as volatile"), three lessons (splits; stale and fat-finger prints; free data is survivor-only), the plot, the repo link.
4. Save `panel.parquet` and fill in the project log.

## Sanity checks and definition of done

The project is done when all five checks below are run and their results are written down. Passing all of them is not required. A failed check that you explain is a finding, not a failure.

| Check | Pass condition | Block |
| --- | --- | --- |
| Planted errors | 5 of 5 caught, no false positives within ±5 sessions | 6 |
| Splits detected vs vendor | Every date in the `splits` column found by ratio detection; no extra detections | 4 |
| Your adjustment vs `Adj Close` | Daily returns match except on ex-dividend dates, where the gap ≈ dividend / prior close | 5 |
| Plausible vols | Cleaned large caps fall within about 15–60% annualised; anything outside gets investigated | 7 |
| Row reconciliation | Per ticker: raw rows = kept + flagged-and-dropped, printed by `finalize()` | 5 |

Stop rule: if a block runs over by 50%, write down where you stopped and move to the next block. The 48-hour window matters more than polish.

## Recommended resources

Read these when a block needs them, not up front. The total is under 90 minutes.

| Resource | Use it for | Block | Time |
| --- | --- | --- | --- |
| [Yahoo help: What is the adjusted close?](https://help.yahoo.com/kb/SLN28256.html) | How Yahoo applies split and dividend multipliers (CRSP convention) | 2, 4 | 5 min |
| [Ian Gow, "Stock returns on Yahoo Finance"](https://iangow.github.io/notes/published/yahoo-returns.html) | Backing dividends out of close vs adjusted; a model for the adj-close check | 4, 5 | 15 min |
| [yfinance docs](https://ranaroussi.github.io/yfinance/) | `download` and `Ticker.history` arguments, `actions`, `repair` | 2 | 10 min |
| [pandas\_market\_calendars docs](https://pandas-market-calendars.readthedocs.io/) | `get_calendar("NYSE")`, `valid_days`, early closes | 3, 5 | 10 min |
| [McKinney, *Python for Data Analysis* 3e (free online)](https://wesmckinney.com/book/) | Ch. 7 (cleaning, missing data) and Ch. 11 (time series, resampling, rolling windows) | 3, 5 | Skim 20 min |
| [pandas guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html) | `ffill(limit=...)`, NA semantics, why returns shouldn't be filled | 5 | 10 min |
| [NIST e-Handbook: Detection of outliers](https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) | The modified z-score and the 3.5 cutoff (Iglewicz & Hoaglin) | 5 | 10 min |
| [Fed SR 11-7, model risk guidance](https://www.federalreserve.gov/supervisionreg/srletters/sr1107.htm) | The data-quality language behind the README's "why this matters" line | 7 | 10 min |
| Cont (2001), "Empirical properties of asset returns: stylized facts and statistical issues," *Quantitative Finance* 1(2) | Why a fixed 25% outlier cutoff fails on fat tails; also sets up Project 3 | 5 (optional) | 20 min |

The Yahoo help page and the Gow note were checked on Dec 7, 2026. The other links point to official docs, but check them when you open them.

## Job-search payoff

The project's value is one resume bullet, one interview answer and the input to Project 2. It answers postings that ask for "large/messy real-world data" and model-validation postings that ask how you check inputs.

**Draft resume bullet (Projects section, for review, not final):** Built a documented cleaning pipeline for 10 years of daily prices on 25 US equities. It detects splits, stale quotes and fat-finger prints with rules validated against planted errors (5/5 caught), and quantifies each rule's effect on volatility, e.g. an unadjusted split inflating annualised vol about 3×. Fill in the real numbers after block 7.

**Interview line:** "I took ten years of messy daily prices, found splits, stale quotes and fat-finger prints with rules I could defend, proved the rules worked by planting known errors, and showed how much each skipped step would have distorted volatility."

**Handoff to Project 2:** `panel.parquet` loads straight into DuckDB. Every rolling return, vol and drawdown query there gets checked against the pandas numbers in the decision log.

### Log

| Date | Block(s) | Status | Note |
| --- | --- | --- | --- |
| — | — | Not started | The 48 hours start at block 1 |
