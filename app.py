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

    return (ask,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Investment Club Analyzer

    Explore investment portfolios, trading activity, and market prices in one place.

    Select a portfolio to understand its investments, compare trading costs, and explore real cryptocurrency prices.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🪙 Cryptocurrency Market Prices

    Explore real Bitcoin and Ethereum price snapshots from CoinGecko.

    *Prices reflect the last data download and are not updated in real time.*
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            asset_name,
            price_usd,
            fetched_at
        FROM market_prices
        ORDER BY asset_name
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Portfolio Overview

    Select a portfolio to explore its investment activity, trading volume, and fees.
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

    portfolios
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
    return (portfolio_selector,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Trading History

    Explore the purchases and sales made by the selected portfolio.
    """)
    return


@app.cell
def _(ask, portfolio_selector):
    selected_trades = ask("""
        SELECT
            a.asset_name,
            t.trade_date,
            t.trade_type,
            t.quantity,
            t.price_per_unit,
            t.fee
        FROM trades t
        JOIN assets a
            ON t.asset_id = a.asset_id
        WHERE t.portfolio_id = ?
        ORDER BY t.trade_date DESC
    """, [portfolio_selector.value])

    selected_trades
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Portfolio Performance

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

    portfolio_metrics
    return (portfolio_metrics,)


@app.cell
def _(mo, portfolio_metrics):
    metrics = portfolio_metrics.row(0, named=True)

    mo.hstack(
        [
            mo.md(
                f"### {metrics['total_trades']:,}\n"
                "**Total Trades**"
            ),
            mo.md(
                f"### ${metrics['trading_volume']:,.2f}\n"
                "**Trading Volume**"
            ),
            mo.md(
                f"### ${metrics['total_fees']:,.2f}\n"
                "**Total Fees**"
            ),
        ],
        justify="space-around",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Trading Fees by Asset Type

    Compare how much the selected portfolio has paid in trading fees for stocks, ETFs, and cryptocurrencies.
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

    fees_by_type

    return (fees_by_type,)


@app.cell
def _(fees_by_type):
    import altair as alt

    chart_data = fees_by_type.to_dicts()

    fees_chart = (
        alt.Chart(alt.Data(values=chart_data))
        .mark_bar(cornerRadiusEnd=5)
        .encode(
            x=alt.X(
                "asset_type:N",
                title="Asset Type",
                sort="-y"
            ),
            y=alt.Y(
                "total_fees:Q",
                title="Trading Fees ($)"
            ),
            color=alt.Color(
                "asset_type:N",
                title="Asset Type"
            ),
            tooltip=[
                alt.Tooltip("asset_type:N", title="Asset Type"),
                alt.Tooltip("total_fees:Q", title="Total Fees", format="$.2f")
            ]
        )
        .properties(
            title="Trading Fees by Asset Type",
            height=300
        )
    )

    fees_chart

    return


if __name__ == "__main__":
    app.run()
