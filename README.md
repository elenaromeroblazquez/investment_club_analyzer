# Investment Club Analyzer

## The Plan

My project is an Investment Club Analyzer, an interactive app for investment club managers and members. I will ask someone outside this course to test it.

Users will be able to select a portfolio or asset type and see trading activity, total traded value, and trading fees. The app will show the results in a table and a chart.

I will reuse my Investment Club database from the database project. I will also add real cryptocurrency market prices from the CoinGecko API, loaded into a new table using Python.

The data source is https://www.coingecko.com/en/api.

The app will use SQL JOINs to connect trades, assets, portfolios, and market prices. This will allow users to compare investment activity and trading costs.
An AI model will explain the results in simple language and highlight useful information for the manager. This will make the data easier to understand without needing to know SQL.



## How to Use It

**Live App:** https://investment-club-analyzer.onrender.com/

Investment Club Analyzer is an interactive dashboard designed for investment club managers and members.

Users can select one of 18 portfolios to explore trading activity, transaction costs, and portfolio holdings. They can also filter purchases and sales, compare cryptocurrency market prices, and generate AI-powered explanations of their portfolio's activity.

The application combines simulated investment club transactions with real cryptocurrency price data from CoinGecko.

To run the application locally:

```bash
uv sync
uv run python db/build.py
uv run marimo run app.py
```
