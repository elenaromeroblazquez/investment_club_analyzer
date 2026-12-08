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


## The Person Who Tried It

### What the user did

The user explored different portfolios, compared trading activity and fees, filtered buy and sell transactions, and used the AI feature to better understand the financial data.

### Questions the user asked

- Can I view purchases and sales separately?
- How do I know the numbers are correct?

### Improvements made

- Improved the visual presentation of data verification.
- Organized the AI-generated explanations into shorter, more readable sections.

These improvements make the dashboard more intuitive, accessible, and easier to navigate for users without technical or financial expertise.


## How I Know These Numbers Are Right

To verify the accuracy of the dashboard, I calculated three key metrics independently using SQL and Python:

- Total number of trades.
- Total trading volume.
- Total trading fees.

For example, Portfolio 1 has 25 trades, a total trading volume of $50,388.02, and total trading fees of $9.50.

Both methods return the same results.

The application automatically performs these checks whenever the user selects a different portfolio. Python assertions detect any differences between the two calculations.

The results of this verification are displayed in section 06, Data & Methodology, so users can see whether the checks have passed.


## Your SQL Join and Your AI Step

### SQL Join

[View the SQL query in app.py](https://github.com/elenaromeroblazquez/investment_club_analyzer/blob/main/app.py#L323-L334)


This query joins the `trades` and `assets` tables using `asset_id`.

It filters the transactions by the selected portfolio and calculates the total trading volume for each asset by multiplying quantity by price per unit.

The results are sorted from highest to lowest trading volume, showing up to five assets in the chart.

This helps investment club managers understand which assets generate the most trading activity in monetary terms.

### AI Step

[View the AI function in app.py](https://github.com/elenaromeroblazquez/investment_club_analyzer/blob/main/app.py#L1169)

The application uses OpenRouter to generate personalized explanations based on the selected portfolio's trading data.

The AI receives 3 metrics: total trades, trading volume, and trading fees. It explains these numbers in simple English, organized into 3 sections: Trading Activity, Trading Costs, and Key Takeaway.

The main purpose of this is to help users understand financial data without requiring technical or financial expertise.

The AI explains the available data without inventing figures or recommending investments.


## The Verification Question

The AI coding assistant initially created a chart showing the five most traded assets, but I felt that its purpose was not clear enough for a first-time user.

I changed the heading and added an explanation clarifying that trading volume represents the total monetary value of purchases and sales, rather than portfolio value or investment profit.

I reviewed the SQL query to verify that this explanation matched how trading volume was calculated.

[View the corresponding SQL query](https://github.com/elenaromeroblazquez/investment_club_analyzer/blob/main/app.py#L323-L334)


## Going Further

I wanted to go beyond the basic project requirements and create a dashboard that feels like a real financial analytics product.

I added several additional features:

- Interactive transaction filters and paginated transaction history.
- Portfolio holdings analysis.
- Trading activity and fee breakdowns.
- Cryptocurrency market price cards with data update timestamps.
- Customized financial indicators, charts, and tables.
- Clear explanations to help users interpret the results.

My goal was to combine financial analysis, database management, artificial intelligence, and data storytelling in a single user-friendly application.