import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    import duckdb
    import polars as pl

    database = mo.notebook_dir() / "db" / "database.duckdb"

    def ask(sql, params=None):
        with duckdb.connect(str(database), read_only=True) as con:
            result = con.execute(sql, params or [])
            return pl.DataFrame(result.fetchall(), schema=result.description and [col[0] for col in result.description], orient="row")

    return ask, pl


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **📊 Investment Club Analyzer**

    ###**Your investments, explained.**
    ####18 Portfolios · Real Crypto Market Data · AI-Powered Insights
    Explore portfolios, analyze trading activity, understand transaction costs, and discover market insights — all in one place.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 01 · Portfolio Overview

    ###**Your portfolio at a glance.**

    Select a portfolio below to explore its trading activity and key financial metrics.
    """)
    return


@app.cell
def _(ask):
    portfolios = ask("""
        SELECT
            portfolio_id,
            portfolio_name
        FROM portfolios
        ORDER BY portfolio_id
    """)

    return (portfolios,)


@app.cell
def _(mo, portfolios):
    portfolio_options = {
        row["portfolio_name"]: row["portfolio_id"]
        for row in portfolios.iter_rows(named=True)
    }

    portfolio_selector = mo.ui.dropdown(
        options=portfolio_options,
        value="Portfolio 1",
        label="Choose a portfolio",
    )

    portfolio_selector
    return portfolio_options, portfolio_selector


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##**→ Portfolio Performance**

    Key trading metrics for the selected portfolio.
    """)
    return


@app.cell
def _(ask, portfolio_selector):
    portfolio_metrics = ask("""
        SELECT
            COUNT(*) AS total_trades,
            COALESCE(
                ROUND(SUM(quantity * price_per_unit), 2),
                0
            ) AS trading_volume,
            COALESCE(
                ROUND(SUM(fee), 2),
                0
            ) AS total_fees
        FROM trades
        WHERE portfolio_id = ?
    """, [portfolio_selector.value])
    return (portfolio_metrics,)


@app.cell
def _(mo, portfolio_metrics):
    metrics = portfolio_metrics.row(0, named=True)

    def metric_card(label, value):
        return mo.Html(f"""
            <div style="
                background: #103D31;
                border: 1px solid #217A57;
                border-radius: 16px;
                padding: 24px;
                min-height: 110px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            ">
                <div style="
                    color: white;
                    font-size: 27px;
                    font-weight: 700;
                    margin-bottom: 12px;
                ">{value}</div>

                <div style="
                    color: #A7E3CB;
                    font-size: 11px;
                    font-weight: 600;
                    letter-spacing: 1px;
                ">{label}</div>
            </div>
        """)

    mo.hstack(
        [
            metric_card(
                "TOTAL TRADES",
                f"{metrics['total_trades']:,}"
            ),
            metric_card(
                "TRADING VOLUME",
                f"${metrics['trading_volume']:,.2f}"
            ),
            metric_card(
                "TOTAL FEES",
                f"${metrics['total_fees']:,.2f}"
            ),
        ],
        widths="equal",
        gap=1.5,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 02 · Trading Activity & Costs

    ###**Understand where your trading money goes.**
    Explore trading fees by asset type and review the purchases and sales made by your selected portfolio.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##**→ Trading Fees by Asset Type**

    Compare trading fees across stocks, ETFs, and cryptocurrencies.
    """)
    return


@app.cell
def _(ask, portfolio_selector):
    fees_by_type = ask("""
        SELECT
            a.asset_type,
            ROUND(SUM(t.fee), 2) AS total_fees
        FROM trades t
        JOIN assets a
            ON t.asset_id = a.asset_id
        WHERE t.portfolio_id = ?
        GROUP BY a.asset_type
        ORDER BY total_fees DESC
    """, [portfolio_selector.value])
    return (fees_by_type,)


@app.cell
def _(fees_by_type):
    import altair as alt

    chart_data = fees_by_type.to_dicts()

    fees_chart = (
        alt.Chart(alt.Data(values=chart_data))
        .mark_bar(
            cornerRadiusTopLeft=6,
            cornerRadiusTopRight=6,
            size=65
        )
        .encode(
            x=alt.X(
                "asset_type:N",
                title="Asset Type",
                sort=["stock", "ETF", "crypto"],
                axis=alt.Axis(labelAngle=0)
            ),
            y=alt.Y(
                "total_fees:Q",
                title="Trading Fees ($)"
            ),
       
            color=alt.Color(
            "asset_type:N",
            scale=alt.Scale(
                domain=["stock", "ETF", "crypto"],
                range=["#F2C14E", "#E76F51", "#4285C5"]
            ),
            legend=None
    ),
            tooltip=[
                alt.Tooltip("asset_type:N", title="Asset Type"),
                alt.Tooltip(
                    "total_fees:Q",
                    title="Total Fees",
                    format="$.2f"
                )
            ]
        )
        .properties(
            width="container",
            height=300
        )
    )

    fees_chart
    return (alt,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##**→ Transaction History**

    A detailed look at the selected portfolio's trades.
    """)
    return


@app.cell
def _(mo):
    transaction_filter = mo.ui.dropdown(
        options={
            "All Transactions": "all",
            "Buy Only": "buy",
            "Sell Only": "sell",
        },
        value="All Transactions",
        label="Transaction Type",
    )

    transaction_filter
    return (transaction_filter,)


@app.cell
def _(ask, mo, portfolio_selector, transaction_filter):
    selected_trades = ask("""
        SELECT
            a.asset_name AS "Asset",
            t.trade_date AS "Date",
            CASE
                WHEN t.trade_type = 'buy' THEN 'Buy'
                ELSE 'Sell'
            END AS "Transaction",
            t.quantity AS "Units",
            ROUND(t.price_per_unit, 2) AS "Unit Price ($)",
            ROUND(t.quantity * t.price_per_unit, 2) AS "Trade Value ($)",
            ROUND(t.fee, 2) AS "Fee ($)"
        FROM trades t
        JOIN assets a
            ON t.asset_id = a.asset_id
        WHERE t.portfolio_id = ?
          AND (? = 'all' OR t.trade_type = ?)
        ORDER BY t.trade_date DESC
    """, [
        portfolio_selector.value,
        transaction_filter.value,
        transaction_filter.value
    ])

    mo.ui.table(
        selected_trades,
        pagination=True,
        page_size=10,
        label="Portfolio transactions"
    )

    return (selected_trades,)


@app.cell
def _(mo, selected_trades, transaction_filter):
    filtered_count = len(selected_trades)

    if transaction_filter.value == "buy":
        transaction_label = "Buy Transactions"
    elif transaction_filter.value == "sell":
        transaction_label = "Sell Transactions"
    else:
        transaction_label = "Total Transactions"

    mo.md(
        f"**{transaction_label}: {filtered_count}**"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #  03 · Portfolio Holdings

    ###**Discover what's inside your portfolio.**
    Explore the assets held by your selected portfolio and see how many units it owns.

    *Holdings are calculated from simulated purchases and sales. They do not represent live account balances.*
    """)
    return


@app.cell
def _(alt, pl, portfolio_holdings):
    holdings_composition = (
        portfolio_holdings
        .group_by("Asset Type")
        .agg(pl.len().alias("Number of Assets"))
    )

    composition_chart = (
        alt.Chart(alt.Data(values=holdings_composition.to_dicts()))
        .mark_bar(
            cornerRadiusTopLeft=6,
            cornerRadiusTopRight=6,
            size=65
        )
        .encode(
            x=alt.X(
                "Asset Type:N",
                title="Asset Type",
                axis=alt.Axis(labelAngle=0)
            ),
            y=alt.Y(
                "Number of Assets:Q",
                title="Number of Assets",
                axis=alt.Axis(tickMinStep=1)
            ),
            color=alt.Color(
                "Asset Type:N",
                scale=alt.Scale(
                    domain=["stock", "ETF", "crypto"],
                    range=["#F2C14E", "#E76F51", "#4285C5"]
                ),
                legend=None
            ),
            tooltip=[
                alt.Tooltip("Asset Type:N"),
                alt.Tooltip("Number of Assets:Q")
            ]
        )
        .properties(
            width="container",
            height=250,
            title="Portfolio Composition by Asset Type"
        )
    )

    composition_chart
    return


@app.cell
def _(ask, mo, portfolio_selector):
    portfolio_holdings = ask("""
        SELECT
            a.asset_name AS "Asset",
            a.asset_type AS "Asset Type",
            SUM(
                CASE
                    WHEN t.trade_type = 'buy' THEN t.quantity
                    ELSE -t.quantity
                END
            ) AS "Units Held"
        FROM trades t
        JOIN assets a
            ON t.asset_id = a.asset_id
        WHERE t.portfolio_id = ?
        GROUP BY a.asset_name, a.asset_type
        HAVING SUM(
            CASE
                WHEN t.trade_type = 'buy' THEN t.quantity
                ELSE -t.quantity
            END
        ) > 0
        ORDER BY "Units Held" DESC
    """, [portfolio_selector.value])

    mo.ui.table(
        portfolio_holdings,
        pagination=True,
        page_size=10,
        label="Current portfolio holdings"
    )
    return (portfolio_holdings,)


@app.cell
def _(ask, mo, portfolio_selector):

    negative_holdings = ask("""
        SELECT
            a.asset_name AS "Asset",
            SUM(
                CASE
                    WHEN t.trade_type = 'buy' THEN t.quantity
                    ELSE -t.quantity
                END
            ) AS "Net Units"
        FROM trades t
        JOIN assets a ON t.asset_id = a.asset_id
        WHERE t.portfolio_id = ?
        GROUP BY a.asset_name
        HAVING SUM(
            CASE
                WHEN t.trade_type = 'buy' THEN t.quantity
                ELSE -t.quantity
            END
        ) < 0
    """, [portfolio_selector.value])

    if len(negative_holdings) == 0:
        check_message = mo.callout(
            mo.md("**Holdings check passed:** No negative positions detected."),
            kind="success"
        )
    else:
        check_message = mo.callout(
            mo.md(
                f"**Data quality warning:** "
                f"{len(negative_holdings)} assets have negative net units."
            ),
            kind="warn"
        )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 04 · Cryptocurrency Market Watch

    ###**A snapshot of the crypto market.**
    Explore real Bitcoin and Ethereum prices downloaded from CoinGecko.

    *Market prices are historical snapshots from the latest download, not live quotes. Portfolio trades are simulated.*
    """)
    return


@app.cell
def _(ask, mo):
    market_data = ask("""
        SELECT
            asset_name,
            price_usd,
            fetched_at
        FROM market_prices
        ORDER BY asset_name
    """)

    def crypto_card(name, symbol, price):
        return mo.Html(f"""
            <div style="
                background: #103D31;
                border: 1px solid #217A57;
                border-radius: 16px;
                padding: 24px;
                min-height: 125px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            ">
                <div style="
                    color: #A7E3CB;
                    font-size: 12px;
                    font-weight: 600;
                    letter-spacing: 1px;
                    margin-bottom: 14px;
                ">{name} · {symbol}</div>

                <div style="
                    color: white;
                    font-size: 28px;
                    font-weight: 700;
                    margin-bottom: 12px;
                ">${price:,.2f}</div>

                <div style="
                    color: #A7E3CB;
                    font-size: 11px;
                ">USD · Latest downloaded price</div>
            </div>
        """)

    crypto_prices = {
        row["asset_name"]: row["price_usd"]
        for row in market_data.iter_rows(named=True)
    }

    mo.hstack(
        [
            crypto_card(
                "BITCOIN",
                "BTC",
                crypto_prices["Bitcoin"]
            ),
            crypto_card(
                "ETHEREUM",
                "ETH",
                crypto_prices["Ethereum"]
            ),
        ],
        widths="equal",
        gap=1.5,
    )
    return (market_data,)


@app.cell
def _(market_data, mo):
    last_update = market_data["fetched_at"].max()

    mo.md(
        f"""
        **Data last updated:** {last_update.strftime('%B %d, %Y at %H:%M')} UTC

        *Source: CoinGecko API. Prices are in USD and represent a snapshot,
        not live market quotes.*
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 05 · AI Portfolio Insights

    ###**Your portfolio, explained in seconds.**
    Understand your investment activity without needing to analyze complex financial data.

    Select a portfolio above and generate a simple AI-powered summary of its trading activity, total volume, and fees.

    *AI insights are for educational purposes and do not provide personalized investment advice.*
    """)
    return


@app.cell
def _(mo):
    insights_button = mo.ui.run_button(
        label="Generate AI Insights",
        kind="success"
    )

    insights_button
    return (insights_button,)


@app.cell
def _():
    import os
    import requests
    from dotenv import load_dotenv

    load_dotenv()

    def generate_portfolio_insights(portfolio_name, metrics):
        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            return "OpenRouter API key is missing."

        prompt = f"""
        Explain the following investment portfolio activity
        in simple English.

        Portfolio: {portfolio_name}
        Total trades: {metrics['total_trades']}
        Total trading volume: ${metrics['trading_volume']:,.2f}
        Total trading fees: ${metrics['total_fees']:,.2f}

        Write a short, clear explanation for an investment
        club member who does not understand financial data.

        Explain what the numbers mean and how the manager
        could use this information.

        Use no more than 100 words.
        Do not invent numbers.
        Do not recommend buying or selling investments.
        Trading volume is not portfolio value.
        """

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
               "model": "deepseek/deepseek-v4.1-flash-1017",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a financial data analyst. "
                            "Explain facts clearly and accurately."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                "max_tokens": 1000,
            },
            timeout=45,
        )

        response.raise_for_status()

    
        data = response.json()
        message = data["choices"][0]["message"]
        content = message.get("content")

        if not isinstance(content, str) or not content.strip():
            return (
                "The AI did not return an explanation. "
                "Please click Generate AI Insights again."
            )

        return content.strip()

    return generate_portfolio_insights, requests


@app.cell
def _(
    generate_portfolio_insights,
    insights_button,
    mo,
    portfolio_metrics,
    portfolio_options,
    portfolio_selector,
    requests,
):
    mo.stop(
        not insights_button.value,
        mo.md("Click **Generate AI Insights** to analyze your portfolio.")
    )

    selected_portfolio_name = next(
        name
        for name, portfolio_id in portfolio_options.items()
        if portfolio_id == portfolio_selector.value
    )

    current_metrics = portfolio_metrics.row(0, named=True)

    try:
        ai_insight = generate_portfolio_insights(
            selected_portfolio_name,
            current_metrics
        )

        # Display the AI explanation in a styled card
        insight_result = mo.Html(f"""
            <div style="
                background: #103D31;
                border: 1px solid #217A57;
                border-radius: 16px;
                padding: 26px;
                color: white;
                line-height: 1.8;
                box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            ">
                <div style="
                    color: #A7E3CB;
                    font-size: 11px;
                    font-weight: 700;
                    letter-spacing: 1px;
                    margin-bottom: 12px;
                ">AI PORTFOLIO ANALYSIS</div>

                <div style="
                    font-size: 20px;
                    font-weight: 700;
                    margin-bottom: 14px;
                ">{selected_portfolio_name}</div>

                <div style="
                    font-size: 14px;
                    line-height: 1.8;
                    white-space: pre-wrap;
                ">{ai_insight}</div>

                <div style="
                    border-top: 1px solid #217A57;
                    margin-top: 20px;
                    padding-top: 12px;
                    color: #A7E3CB;
                    font-size: 11px;
                ">AI-generated explanation based on SQL results</div>
            </div>
        """)

    except Exception as error:
        if isinstance(error, requests.exceptions.HTTPError):
            try:
                details = error.response.json().get("error", {})
                if isinstance(details, dict):
                    reason = details.get("message", "No details provided")
                else:
                    reason = str(details)
            except ValueError:
                reason = "No error details available"

            error_message = (
                f"OpenRouter HTTP {error.response.status_code}: {reason}"
            )
        else:
            error_message = f"Error: {type(error).__name__}"

        insight_result = mo.callout(
            mo.md(error_message),
            kind="warn"
        )

    insight_result

    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 06 · Data & Methodology

    ###**Reliable insights start with reliable data.**
    This dashboard combines simulated Investment Club trading data with real cryptocurrency price snapshots from CoinGecko.

    We use SQL to analyze portfolios and Python to independently verify key results.

    *The dashboard is designed for educational analysis, not investment recommendations.*
    """)
    return


@app.cell
def _(ask, mo, portfolio_metrics, portfolio_selector):
    verification_trades = ask("""
        SELECT
            quantity,
            price_per_unit,
            fee
        FROM trades
        WHERE portfolio_id = ?
    """, [portfolio_selector.value])

    python_trade_count = len(verification_trades)

    python_volume = round(
        sum(
            row["quantity"] * row["price_per_unit"]
            for row in verification_trades.iter_rows(named=True)
        ),
        2
    )

    python_fees = round(
        sum(verification_trades["fee"].to_list()),
        2
    )

    sql_metrics = portfolio_metrics.row(0, named=True)

    assert python_trade_count == sql_metrics["total_trades"]
    assert abs(python_volume - sql_metrics["trading_volume"]) < 0.01
    assert abs(python_fees - sql_metrics["total_fees"]) < 0.01

    mo.callout(
        mo.md(
            "**Verification passed!**\n\n"
            f"- Total trades: {python_trade_count:,}\n"
            f"- Trading volume: ${python_volume:,.2f}\n"
            f"- Total fees: ${python_fees:,.2f}\n\n"
            "Python calculations match the SQL results."
        ),
        kind="success"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ###**Data Sources**

    **Investment Club Database**

    The dashboard uses a DuckDB database containing simulated investment club data, including portfolios, assets, and trading transactions.

    **Cryptocurrency Market Data**

    Bitcoin and Ethereum prices are downloaded from the CoinGecko API using Python and stored in DuckDB.

    These prices represent a snapshot from the last download, not live market prices.

    ###**How the Analysis Works**

    - **Total Trades:** Number of transactions in the selected portfolio.
    - **Trading Volume:** Total value of purchases and sales, excluding fees.
    - **Total Fees:** Sum of trading commissions.
    - **Trading Fees by Asset Type:** Fees grouped into stocks, ETFs, and cryptocurrencies.
    - **AI Insights:** Simple explanations generated from SQL results using OpenRouter.

    ###**Data Verification**

    Python independently calculates the number of trades, trading volume, and total fees.

    These results are compared with the SQL calculations to check their accuracy.

    ###**Important Limitations**

    - Investment club transactions are simulated.
    - Cryptocurrency prices come from real market data, but are not continuously updated.
    - Trading volume does not represent portfolio value or investment profit.
    - AI explanations are informational and are not investment recommendations.
    """)
    return


if __name__ == "__main__":
    app.run()
