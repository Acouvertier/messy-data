## What has to be true of a daily price panel before its returns can be trusted, and how much does each skipped step distort volatility and drawdown?

Its generally considered "simple" to process the financial data that goes into a model. So much so that it is routinely overlooked in favor of the mathematics of the model, which themselves make assumptions about the very same "simple" data. However, corporate actions such as stock-splits, renaming, and delisting can change the history in a process that leads to a adjustments. These adjustments are back propogated to a give a continuous history but directly introduce look ahead bias. This project aims to select publicly available data and identify how these corporate actions influence returns and the corresponding volatility and drawdown. 

The dataset will consist of stocks from the 2015-2026 calendar years with the aim to identify 25 tickers that include a mix of the three main issues plus additional categories:

- Splits: Companies with known stock splits
- Renamed: Companies with renamings (at least 1) 
- Delisted: Companies that start after 2016 or finish before 2026
- Thin: Small caps
- Controls: steady large caps

| Ticker | Category | Detail | Note |
| --- | --- | --- | --- |

the *Mini Project 1* markdown file contains additional details to address issues associated with dividents, auto-adjusting, identifying name changes, and delisting.

This file will be updated as the project progresses.