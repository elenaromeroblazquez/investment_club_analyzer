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
    # **📊 INVESTMENT CLUB ANALYZER**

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

    See how many trades this portfolio has made, how much money was traded, and how much was paid in fees.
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
    *Trading Volume represents the total value of all purchases and sales. It does not represent the current portfolio value or investment returns.*
    """)
    return


@app.cell
def _(mo, portfolio_metrics, portfolio_options, portfolio_selector):
    overview_metrics = portfolio_metrics.row(0, named=True)

    overview_portfolio_name = next(
        name
        for name, portfolio_id in portfolio_options.items()
        if portfolio_id == portfolio_selector.value
    )

    overview_summary = (
        f"### {overview_portfolio_name}\n\n"
        f"- Completed **{overview_metrics['total_trades']:,} trades**\n"
        f"- Total trading volume: **USD {overview_metrics['trading_volume']:,.2f}**\n"
        f"- Total trading fees: **USD {overview_metrics['total_fees']:,.2f}**"
    )

    mo.callout(
        mo.md(
            "**WHAT DO THESE NUMBERS TELL US?**\n\n"
            + overview_summary
        ),
        kind="success"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 02 · Trading Activity & Costs

    ###**Understand how your portfolio trades.**
    See how often your portfolio buys and sells, which assets are traded the most, and how much you pay in trading fees.
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ##**→ Does this portfolio <span style="color:#2563EB">buy</span> or <span style="color:#F97316">sell</span> more often?**

    Compare the number of purchases and sales made by the selected portfolio.
    """)
    return


@app.cell
def _(alt, ask, portfolio_selector):
    buy_sell_data = ask("""
        SELECT
            CASE
                WHEN trade_type = 'buy' THEN 'Buy'
                ELSE 'Sell'
            END AS transaction_type,
            COUNT(*) AS number_of_trades
        FROM trades
        WHERE portfolio_id = ?
        GROUP BY trade_type
        ORDER BY transaction_type
    """, [portfolio_selector.value])

    buy_sell_chart = (
        alt.Chart(alt.Data(values=buy_sell_data.to_dicts()))
        .mark_arc(innerRadius=65)
        .encode(
            theta=alt.Theta(
                "number_of_trades:Q",
                title="Number of Trades"
            ),
    
    color=alt.Color(
        "transaction_type:N",
        scale=alt.Scale(
            domain=["Buy", "Sell"],
            range=["#2563EB", "#F97316"]
        ),
        legend=None
    ),

            tooltip=[
                alt.Tooltip("transaction_type:N", title="Type"),
                alt.Tooltip("number_of_trades:Q", title="Trades")
            ]
        )
        .properties(
            width="container",
            height=280,
        )
    )

    buy_sell_chart
    return (buy_sell_data,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    *This chart compares the number of purchases (blue) and sales (orange). A larger section means more transactions of that type, not more money traded.*
    """)
    return


@app.cell
def _(buy_sell_data, mo):
    buy_count = sum(
        row["number_of_trades"]
        for row in buy_sell_data.iter_rows(named=True)
        if row["transaction_type"] == "Buy"
    )

    sell_count = sum(
        row["number_of_trades"]
        for row in buy_sell_data.iter_rows(named=True)
        if row["transaction_type"] == "Sell"
    )

    total_operations = buy_count + sell_count

    buy_percentage = (
        buy_count / total_operations * 100
        if total_operations > 0 else 0
    )

    sell_percentage = (
        sell_count / total_operations * 100
        if total_operations > 0 else 0
    )

    mo.md(
        f"🔵 **BUY:** {buy_count} trades ({buy_percentage:.1f}%)"
        f"\n\n"
        f"🟠 **SELL:** {sell_count} trades ({sell_percentage:.1f}%)"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##**→ Which assets are traded the most?**

    Discover which five assets have the highest total trading volume in the selected portfolio.
    """)
    return


@app.cell
def _(alt, ask, portfolio_selector):
    top_traded_assets = ask("""
        SELECT
            a.asset_name AS asset_name,
            ROUND(SUM(t.quantity * t.price_per_unit), 2) AS trading_volume
        FROM trades t
        JOIN assets a
            ON t.asset_id = a.asset_id
        WHERE t.portfolio_id = ?
        GROUP BY a.asset_name
        ORDER BY trading_volume DESC
        LIMIT 5
    """, [portfolio_selector.value])

    # Green shades from darkest to lightest
    green_shades = [
        "#103D31",
        "#217A57",
        "#39956E",
        "#63B58E",
        "#A7E3CB"
    ]

    top_assets_rows = top_traded_assets.to_dicts()

    for i, asset in enumerate(top_assets_rows):
        asset["bar_color"] = green_shades[i]

    top_assets_chart = (
        alt.Chart(alt.Data(values=top_assets_rows))
        .mark_bar(cornerRadiusEnd=5)
        .encode(
            y=alt.Y(
                "asset_name:N",
                title=None,
                sort="-x"
            ),
            x=alt.X(
                "trading_volume:Q",
                title="Trading Volume (USD)"
            ),
            color=alt.Color(
                "bar_color:N",
                scale=None,
                legend=None
            ),
            tooltip=[
                alt.Tooltip("asset_name:N", title="Asset"),
                alt.Tooltip(
                    "trading_volume:Q",
                    title="Trading Volume",
                    format=",.2f"
                )
            ]
        )
        .properties(
            width="container",
            height=280,

        )
    )

    top_assets_chart
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    *This chart shows the 5 assets with the highest trading volume.
    Longer bars mean more money was traded in that asset, including both purchases and sales. The darkest green represents the most traded asset. Trading volume does not mean investment profit or current holdings.*
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **→ How much does trading cost?**

    See how much your portfolio pays in trading fees for stocks, ETFs, and cryptocurrencies.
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


@app.cell
def _(fees_by_type, mo):
    fee_rows = fees_by_type.to_dicts()

    if fee_rows:
        highest_fee_asset = max(
            fee_rows,
            key=lambda row: row["total_fees"]
        )

        fee_asset_type = {
            "stock": "stocks",
            "ETF": "ETFs",
            "crypto": "cryptocurrencies"
        }.get(
            highest_fee_asset["asset_type"],
            highest_fee_asset["asset_type"]
        )

        fee_insight = (
            f"**Key takeaway:** The highest trading fees came from "
            f"**{fee_asset_type}**, with a total of "
            f"**USD {highest_fee_asset['total_fees']:,.2f}**."
        )
    else:
        fee_insight = (
            "**Key takeaway:** No trading fees were recorded "
            "for this portfolio."
        )

    mo.callout(
        mo.md(fee_insight),
        kind="success"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    *This chart compares the total trading fees paid for stocks, ETFs, and cryptocurrencies. Taller bars mean higher transaction costs, not investment losses.*
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **→ What transactions were made?**
    Explore each purchase and sale, including the asset, date, number of units, price, and trading fee.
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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    *Use the ****Transaction Type filter**** to view all trades, only purchases (Buy), or only sales (Sell). The transaction table and count update automatically.*
    """)
    return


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

    trades_per_page = 10
    number_of_pages = max(
        1,
        (len(selected_trades) + trades_per_page - 1) // trades_per_page
    )

    transaction_page = mo.ui.dropdown(
        options={
            f"Page {i} of {number_of_pages}": i
            for i in range(1, number_of_pages + 1)
        },
        value=f"Page 1 of {number_of_pages}",
        label="Browse transactions"
    )

    transaction_page
    return number_of_pages, selected_trades, trades_per_page, transaction_page


@app.cell
def _(mo, number_of_pages, selected_trades, trades_per_page, transaction_page):
    import html as trade_html_tools

    # 1. Select the transactions for the current page
    trade_page_number = transaction_page.value

    trade_page_data = selected_trades.slice(
        (trade_page_number - 1) * trades_per_page,
        trades_per_page
    )

    # 2. Create the table rows
    trade_table_rows = ""

    for trade in trade_page_data.iter_rows(named=True):

        trade_asset = trade_html_tools.escape(str(trade["Asset"]))
        trade_date = trade_html_tools.escape(str(trade["Date"]))
        trade_type = str(trade["Transaction"])

        trade_color = (
            "#2563EB" if trade_type == "Buy" else "#F97316"
        )

        trade_background = (
            "#EFF6FF" if trade_type == "Buy" else "#FFF3E8"
        )

        trade_units = f'{trade["Units"]:,.0f}'
        trade_unit_price = f'{trade["Unit Price ($)"]:,.2f}'
        trade_value = f'{trade["Trade Value ($)"]:,.2f}'
        trade_fee = f'{trade["Fee ($)"]:,.2f}'

        trade_table_rows += f"""
        <tr style="border-bottom:1px solid #E6EEE9;">

            <td style="padding:14px 16px; font-weight:500;">
                {trade_asset}
            </td>

            <td style="padding:14px 16px; color:#61736B;">
                {trade_date}
            </td>

            <td style="padding:14px 16px;">
                <span style="
                    background:{trade_background};
                    color:{trade_color};
                    padding:6px 12px;
                    border-radius:20px;
                    font-size:12px;
                    font-weight:700;
                ">
                    {trade_type}
                </span>
            </td>

            <td style="padding:14px 16px; text-align:right;">
                {trade_units}
            </td>

            <td style="padding:14px 16px; text-align:right;">
                ${trade_unit_price}
            </td>

            <td style="
                padding:14px 16px;
                text-align:right;
                font-weight:600;
            ">
                ${trade_value}
            </td>

            <td style="padding:14px 16px; text-align:right;">
                ${trade_fee}
            </td>

        </tr>
        """

    # 3. Build the custom table
    trade_table_html = f"""
    <div style="
        border:1px solid #DCE8E1;
        border-radius:14px;
        overflow:hidden;
        font-family:inherit;
        background:white;
    ">

        <div style="
            background:#103D31;
            color:white;
            padding:20px 24px;
            display:flex;
            align-items:center;
            justify-content:space-between;
        ">
            <span style="font-size:17px; font-weight:600;">
                Transaction History
            </span>

            <span style="color:#A7E3CB; font-size:13px;">
                {len(selected_trades)} transactions
            </span>
        </div>

        <div style="overflow-x:auto;">
            <table style="
            width:100%;
            table-layout:fixed;
            border-collapse:collapse;
            font-size:12px;
                color:#253D32;
            ">

                <thead style="background:#F0F6F2;">
                    <tr>
                        <th style="padding:15px 16px; text-align:left;">
                            ASSET
                        </th>
                        <th style="padding:15px 16px; text-align:left;">
                            DATE
                        </th>
                        <th style="padding:15px 16px; text-align:left;">
                            TYPE
                        </th>
                        <th style="padding:15px 16px; text-align:right;">
                            UNITS
                        </th>
                        <th style="padding:15px 16px; text-align:right;">
                            UNIT PRICE
                        </th>
                        <th style="padding:15px 16px; text-align:right;">
                            TRADE VALUE
                        </th>
                        <th style="padding:15px 16px; text-align:right;">
                            FEE
                        </th>
                    </tr>
                </thead>

                <tbody>
                    {trade_table_rows}
                </tbody>
            </table>
        </div>

        <div style="
            padding:13px 24px;
            background:#F8FBF9;
            color:#61736B;
            font-size:12px;
            text-align:right;
            border-top:1px solid #E6EEE9;
        ">
            Page {trade_page_number} of {number_of_pages}
            &nbsp; | &nbsp;
            Showing {len(trade_page_data)} transactions
        </div>

    </div>
    """

    # 4. Display the custom table
    mo.Html(trade_table_html)
    return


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

    ###**Discover what is in your portfolio.**
    Discover which investments remain after purchases and sales, and how many units of each asset your portfolio holds.


    *Holdings are calculated from simulated purchases and sales, not live investment accounts.*
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **→ What types of investments does this portfolio hold?**

    See how many different stocks, ETFs, and cryptocurrencies are held in the selected portfolio.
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
        )
    )

    composition_chart
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    *This chart shows the number of different assets held in each category (stocks, ETFs, and cryptocurrencies). It does not represent their market value or percentage of the portfolio's total value.*
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **→ Which investments are still held?**

    Explore the assets that remain after purchases and sales. The table shows each asset's category and the number of units currently held.
    """)
    return


@app.cell
def _(ask, mo, portfolio_selector):
    from html import escape

    # 1. Get the holdings for the selected portfolio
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

    # 2. Build the rows of the custom table
    holdings_rows_html = ""

    for holding in portfolio_holdings.iter_rows(named=True):
        asset_name = escape(str(holding["Asset"]))
        asset_type = escape(
        {"stock": "Stock", "ETF": "ETF", "crypto": "Crypto"}.get(
            str(holding["Asset Type"]),
            str(holding["Asset Type"])
        )
    )

        units = f'{holding["Units Held"]:,.0f}'

        holdings_rows_html += f"""
        <tr>
            <td style="padding:14px 20px; border-bottom:1px solid #E6EEE9;
                       font-weight:500;">
                {asset_name}
            </td>
            <td style="padding:14px 20px; border-bottom:1px solid #E6EEE9;
                       color:#61736B;">
                {asset_type}
            </td>
            <td style="padding:14px 20px; border-bottom:1px solid #E6EEE9;
                       text-align:right; font-weight:600;">
                {units}
            </td>
        </tr>
        """

    # 3. Create the custom table
    holdings_html = f"""
    <div style="
        border:1px solid #DCE8E1;
        border-radius:14px;
        overflow:hidden;
        font-family:inherit;
        background:white;
    ">

        <div style="
            background:#103D31;
            color:white;
            padding:20px 24px;
            display:flex;
            justify-content:space-between;
            align-items:center;
        ">
            <span style="font-size:17px; font-weight:600;">
                Current Investments
            </span>

            <span style="color:#A7E3CB; font-size:13px;">
                {len(portfolio_holdings)} assets
            </span>
        </div>

        <div style="overflow-x:auto;">
            <table style="
                width:100%;
                border-collapse:collapse;
                font-size:14px;
                color:#253D32;
            ">
                <thead style="background:#F0F6F2;">
                    <tr>
                        <th style="padding:15px 20px; text-align:left;">
                            ASSET
                        </th>
                        <th style="padding:15px 20px; text-align:left;">
                            ASSET TYPE
                        </th>
                        <th style="padding:15px 20px; text-align:right;">
                            UNITS HELD
                        </th>
                    </tr>
                </thead>

                <tbody>
                    {holdings_rows_html}
                </tbody>
            </table>
        </div>
    </div>
    """

    # 4. Display the table
    mo.Html(holdings_html)
    return escape, portfolio_holdings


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

    ###**Explore real cryptocurrency market prices.**
    Check the latest downloaded prices of Bitcoin and Ethereum, using real market data from *CoinGecko*.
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

        *Source: CoinGecko API. These are downloaded market price snapshots, not live quotes or portfolio valuations.*

        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 05 · AI Portfolio Insights

    ###**Your portfolio, explained in seconds.**
    Let AI turn your portfolio's trading activity, volume, and fees into a simple explanation anyone can understand.

    *AI insights are for educational purposes and do not provide personalized investment advice.*
    """)
    return


@app.cell
def _(mo):
    insights_button = mo.ui.run_button(
        label='<span style="color:#FFFFFF !important; font-weight:800;">✨ GENERATE AI INSIGHTS</span>',
        kind="success"
    )

    insights_button.style({
        "display": "inline-block",
        "border-radius": "12px",
        "padding": "8px 18px",
        "box-shadow": "0 0 12px rgba(33, 122, 87, 0.45), 0 0 24px rgba(33, 122, 87, 0.18)",
    })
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
    You are explaining investment club trading activity
    to someone who does not understand financial data.

    Portfolio: {portfolio_name}
    Total trades: {metrics['total_trades']}
    Total trading volume: USD {metrics['trading_volume']:,.2f}
    Total trading fees: USD {metrics['total_fees']:,.2f}

    Write a short, useful analysis in very simple English.

    Use EXACTLY these three headings, each on its own line:

    Trading Activity:
    Explain the number of trades and what trading volume means.

    Trading Costs:
    Explain the total fees and what they represent.
    Calculate fees as a percentage of trading volume
    only if trading volume is greater than zero.

    Key Takeaway:
    Explain one useful conclusion a portfolio manager
    can draw from the available data.
    Mention one important limitation.

    Important rules:
    - Maximum 120 words in total.
    - Use short sentences and everyday language.
    - Write one short paragraph under each heading.
    - Do not add other headings or an introduction.
    - Do not use Markdown symbols such as ** or #.
    - Do not repeat the same explanation.
    - Do not invent data or unsupported conclusions.
    - Do not recommend buying or selling investments.
    - Do not claim the portfolio is profitable or unprofitable.
    - Trading volume is not current portfolio value.
    - Trading fees are costs, not investment losses.
    - Write USD before monetary values instead of dollar signs.
    - Do not describe trading activity as high, low, frequent,
      or infrequent without a comparison or benchmark.
    - Do not describe trading fees as cheap, expensive, high,
      or low without a relevant benchmark.
    - Do not assume that a higher trading volume means
      better investment performance.
    - Only draw conclusions directly supported by the
      numbers provided.
    - In the Key Takeaway, explain how the manager can
      monitor trading activity and costs without judging
      whether they are good or bad.
      - Do not imply that the dashboard currently provides
      historical trends or comparisons over time.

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
                            "You are a careful financial data analyst. "
                            "Explain only what the provided data supports. "
                            "Follow the requested format exactly."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                "max_tokens": 2000,
                "reasoning": {"enabled": False},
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
    escape,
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

        # Format the AI explanation into readable sections
        section_titles = {
            "Trading Activity:": "TRADING ACTIVITY",
            "Trading Costs:": "TRADING COSTS",
            "Key Takeaway:": "KEY TAKEAWAY",
        }

        insight_sections_html = ""
        current_title = None
        current_lines = []

        def render_insight_section(title, lines):
            content = escape(" ".join(lines).strip())

            if not content:
                return ""

            heading_html = (
                f'<div style="color:#A7E3CB; '
                f'font-size:12px; font-weight:700; '
                f'letter-spacing:0.8px; margin-bottom:8px;">'
                f'{escape(title)}</div>'
                if title else ""
            )

            return f"""
            <div style="margin-bottom:22px;">
                {heading_html}
                <div style="
                    color:white;
                    font-size:14px;
                    line-height:1.8;
                ">{content}</div>
            </div>
            """

        for line in ai_insight.splitlines():
            clean_line = line.strip()

            if clean_line in section_titles:
                insight_sections_html += render_insight_section(
                    current_title,
                    current_lines
                )

                current_title = section_titles[clean_line]
                current_lines = []

            elif clean_line:
                current_lines.append(clean_line)

        insight_sections_html += render_insight_section(
            current_title,
            current_lines
        )

        # Display the styled AI card
        insight_result = mo.Html(f"""
            <div style="
                background:#103D31;
                border:1px solid #217A57;
                border-radius:16px;
                padding:28px;
                color:white;
                box-shadow:0 4px 12px rgba(0,0,0,0.08);
            ">

                <div style="
                    color:#A7E3CB;
                    font-size:11px;
                    font-weight:700;
                    letter-spacing:1px;
                    margin-bottom:12px;
                ">
                    AI PORTFOLIO ANALYSIS
                </div>

                <div style="
                    font-size:21px;
                    font-weight:700;
                    margin-bottom:24px;
                ">
                    {escape(selected_portfolio_name)}
                </div>

                {insight_sections_html}

                <div style="
                    border-top:1px solid #217A57;
                    padding-top:14px;
                    margin-top:8px;
                    color:#A7E3CB;
                    font-size:11px;
                ">
                    AI-generated explanation based on SQL results
                </div>

            </div>
        """)

    except Exception as error:
        if isinstance(error, requests.exceptions.HTTPError):
            try:
                details = error.response.json().get("error", {})
                if isinstance(details, dict):
                    reason = details.get(
                        "message",
                        "No details provided"
                    )
                else:
                    reason = str(details)
            except ValueError:
                reason = "No error details available"

            error_message = (
                f"OpenRouter HTTP "
                f"{error.response.status_code}: {reason}"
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
    Understanding where the data comes from is just as important as understanding the results.

    This dashboard combines simulated Investment Club trading activity with real cryptocurrency price data from CoinGecko.

    SQL is used to analyze portfolios, while Python independently verifies key financial metrics to ensure accuracy and consistency.

    *This dashboard is designed for educational and analytical purposes, not investment recommendations.*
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

    mo.Html(f"""
    <div style="
        background: #103D31;
        border: 1px solid #217A57;
        border-radius: 16px;
        padding: 26px;
        color: white;
    ">
        <div style="
            color: #A7E3CB;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.5px;
        ">
            DATA QUALITY CHECK
        </div>

        <div style="
            font-size: 24px;
            font-weight: 700;
            margin: 10px 0;
        ">
            All checks passed
        </div>

        <p style="color: #D1E7DD; font-size: 14px;">
            The following metrics have been independently verified.
        </p>

        <div style="
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 12px;
            margin: 24px 0;
        ">
            <div style="background: #28785B; padding: 16px; border-radius: 10px;">
                <div style="color: #A7E3CB; font-size: 11px;">
                    TOTAL TRADES
                </div>
                <div style="font-size: 22px; font-weight: 700;">
                    {python_trade_count:,}
                </div>
            </div>

            <div style="background: #28785B; padding: 16px; border-radius: 10px;">
                <div style="color: #A7E3CB; font-size: 11px;">
                    TRADING VOLUME
                </div>
                <div style="font-size: 22px; font-weight: 700;">
                    ${python_volume:,.2f}
                </div>
            </div>

            <div style="background: #28785B; padding: 16px; border-radius: 10px;">
                <div style="color: #A7E3CB; font-size: 11px;">
                    TRADING FEES
                </div>
                <div style="font-size: 22px; font-weight: 700;">
                    ${python_fees:,.2f}
                </div>
            </div>
        </div>

        <div style="
            border-top: 1px solid #217A57;
            padding-top: 16px;
            font-size: 13px;
            color: #A7E3CB;
        ">
            SQL and Python calculations return matching results
            for all three metrics in the selected portfolio.
        </div>
    </div>
    """)
    return


@app.cell
def _(mo):
    methodology_details = mo.accordion({
       "**DATA SOURCES**": mo.md("""
    <u>Investment Club Database</u>

    The dashboard uses a DuckDB database containing simulated
    investment club data, including portfolios, assets, and
    trading transactions.

    <u>Cryptocurrency Market Data</u>

    Bitcoin and Ethereum prices are downloaded from the
    CoinGecko API using Python and stored in DuckDB.

    These prices represent a snapshot from the last download,
    not live market prices.
    """),

       "**HOW THE ANALYSIS WORKS**": mo.md("""
    - **Total Trades:** Number of transactions in the selected portfolio.
    - **Trading Volume:** Total value of purchases and sales, excluding fees.
    - **Total Fees:** Sum of trading commissions.
    - **Trading Fees by Asset Type:** Fees grouped into stocks, ETFs, and cryptocurrencies.
    - **AI Insights:** Simple explanations generated from SQL results using OpenRouter.
    """),

        "**DATA VERIFICATION**": mo.md("""
    Python independently calculates the number of trades,
    trading volume, and total fees.

    These results are compared with the SQL calculations
    to check their accuracy.
    """),
    "**IMPORTANT LIMITATIONS**": mo.md("""
        <div style="font-size: 14px; line-height: 1.9; color: #666666;">

            <div style="margin-bottom: 10px;">
                <span style="color: #E76F51; margin-right: 12px;">●</span>
                Investment club transactions <u>are simulated</u>.
            </div>

            <div style="margin-bottom: 10px;">
                <span style="color: #E76F51; margin-right: 12px;">●</span>
                Cryptocurrency prices come from real market data,
                but <u>are not continuously updated</u>.
            </div>

            <div style="margin-bottom: 10px;">
                <span style="color: #E76F51; margin-right: 12px;">●</span>
                Trading volume <u>does not represent portfolio value
                or investment profit</u>.
            </div>

            <div>
                <span style="color: #E76F51; margin-right: 12px;">●</span>
                AI explanations <u>are informational</u>
                and are not investment recommendations.
            </div>

        </div>
    """)

    })

    methodology_details
    return


if __name__ == "__main__":
    app.run()
