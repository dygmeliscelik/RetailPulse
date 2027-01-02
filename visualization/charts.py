import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px


def plot_monthly_revenue(monthly_sales):
    fig, ax = plt.subplots()
    months = monthly_sales.index
    revenue = monthly_sales.values
    ax.plot(
    months,
    revenue,
    color="#2563EB",
    linewidth=2.5,
    marker="o",
    markersize=6
)
    ax.set_title(
    "Monthly Net Revenue",
    fontsize=14,
    fontweight="bold",
    pad=15
)
    ax.set_xlabel("Month", fontsize=11)
    ax.set_ylabel("Net Revenue (TL)", fontsize=11)
    fig.tight_layout()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    return fig
def plot_top_selling_products(top_products):
    fig, ax = plt.subplots()
    products = top_products.index
    quantities = top_products.values
    ax.barh(products, quantities, color="#078937")
    ax.set_title("Top 10 Best-Selling Products", fontsize=14, fontweight="bold")
    ax.set_xlabel("Quantity Sold")
    ax.set_ylabel("Product ID")
    fig.tight_layout()
    return fig
def plot_category_revenue(category_revenue):
    fig, ax = plt.subplots()
    categories = category_revenue.index
    net_revenue = category_revenue.values
    ax.bar(categories, net_revenue, color="#CC6F04")
    ax.set_title("Revenue by Product Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("Product Category")
    ax.set_ylabel("Net Revenue (TL)")
    fig.tight_layout()
    return fig 
def plot_payment_distribution(payment_distribution):
    fig, ax = plt.subplots()
    methods = payment_distribution.index
    counts = payment_distribution.values
    ax.pie(counts, labels=methods, autopct="%1.1f%%", startangle=90)
    ax.set_title("Payment Method Distribution", fontsize=14, fontweight="bold")
    fig.tight_layout()
    return fig
def plot_stock_status_distribution(stock_distribution):
    fig, ax = plt.subplots()
    stock_status = stock_distribution.index
    counts = stock_distribution.values
    ax.bar(stock_status, counts, color="#7C3AED")
    ax.set_title("Stock Status Distribution")
    ax.set_xlabel("Stock Status")
    ax.set_ylabel("Number of Products")
    fig.tight_layout()
    return fig 
def plot_order_value_distribution(order_values):
    fig, ax = plt.subplots()
    ax.hist(order_values.values, bins=15, color="#0891B2", edgecolor="white")
    ax.set_title("Order Value Distribution")
    ax.set_xlabel("Order Value(TL)")
    ax.set_ylabel("Number of Orders")
    fig.tight_layout()
    return fig
def plot_revenue_vs_profit(category_data):
    fig, ax = plt.subplots()
    categories = category_data.index
    revenue = category_data["net_revenue"]
    profit = category_data["profit"]
    x = range(len(categories))
    width = 0.35
    ax.bar([i - width / 2 for i in x], revenue, width, label="Revenue", color="#2563EB")
    ax.bar([i + width / 2 for i in x], profit, width, label="Profit", color="#16A34A")
    ax.set_title("Revenue vs Profit by Category")
    ax.set_xlabel("Product Category")
    ax.set_ylabel("Amount (TL)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(categories)
    ax.legend()
    fig.tight_layout()
    return fig
def plot_customer_segments(customer_segments):
    fig, ax = plt.subplots()
    segments = customer_segments.keys()
    counts = [len(customer_segments[segment]) for segment in segments]
    ax.bar(segments, counts, color="#DB2777")
    ax.set_title("Customer Segments")
    ax.set_xlabel("Customer Segment")
    ax.set_ylabel("Number of Customers")
    fig.tight_layout()
    return fig
def plot_daily_sales(daily_sales):
    fig, ax = plt.subplots()
    dates = daily_sales.index
    revenue = daily_sales.values
    ax.plot(dates, revenue, color="#0F766E", linewidth=2, marker="o", markersize=4)
    ax.set_title("Daily Sales Trend")
    ax.set_xlabel("Date")
    ax.set_ylabel("Net Revenue (TL)")
    fig.tight_layout()
    return fig


def _plotly_series_frame(values, dimension_label, metric_label):
    return (
        values.rename(metric_label)
        .rename_axis(dimension_label)
        .reset_index()
    )


def _plotly_ranked_bar(values, dimension_label, metric_label, title):
    data = _plotly_series_frame(values, dimension_label, metric_label)
    figure = px.bar(
        data,
        x=metric_label,
        y=dimension_label,
        orientation="h",
        title=title,
        color_discrete_sequence=["#2563EB"],
        labels={metric_label: metric_label, dimension_label: dimension_label},
    )
    figure.update_yaxes(autorange="reversed")
    figure.update_layout(template="plotly_white", margin=dict(l=12, r=18, t=55, b=12))
    return figure


def plotly_monthly_revenue(monthly_sales):
    data = _plotly_series_frame(monthly_sales, "Month", "Net Revenue (TL)")
    figure = px.line(
        data,
        x="Month",
        y="Net Revenue (TL)",
        markers=True,
        title="Monthly Net Revenue",
        color_discrete_sequence=["#2563EB"],
    )
    figure.update_layout(template="plotly_white", hovermode="x unified")
    return figure


def plotly_daily_sales(daily_sales):
    data = _plotly_series_frame(daily_sales, "Date", "Net Revenue (TL)")
    figure = px.line(
        data,
        x="Date",
        y="Net Revenue (TL)",
        markers=True,
        title="Daily Sales Trend",
        color_discrete_sequence=["#2563EB"],
    )
    figure.update_layout(template="plotly_white", hovermode="x unified")
    return figure


def plotly_category_revenue(category_revenue):
    data = _plotly_series_frame(category_revenue, "Category", "Net Revenue (TL)")
    figure = px.bar(
        data,
        x="Category",
        y="Net Revenue (TL)",
        title="Revenue by Product Category",
        color_discrete_sequence=["#2563EB"],
    )
    figure.update_layout(template="plotly_white")
    return figure


def plotly_city_distribution(city_values, metric_label, title):
    data = _plotly_series_frame(city_values, "City", metric_label)
    figure = px.bar(
        data,
        x=metric_label,
        y="City",
        orientation="h",
        title=title,
        color_discrete_sequence=["#2563EB"],
    )
    figure.update_yaxes(autorange="reversed")
    figure.update_layout(template="plotly_white", margin=dict(l=12, r=18, t=55, b=12))
    return figure


def plotly_payment_distribution(payment_distribution):
    data = _plotly_series_frame(payment_distribution, "Payment Method", "Transactions")
    figure = px.pie(
        data,
        names="Payment Method",
        values="Transactions",
        title="Payment Method Distribution",
        hole=0.38,
        color_discrete_sequence=["#2563EB", "#14243A", "#94A3B8", "#60A5FA"],
    )
    figure.update_traces(textposition="inside", textinfo="percent+label")
    figure.update_layout(template="plotly_white")
    return figure


def plotly_customer_segments(customer_segments):
    data = pd.DataFrame(
        {
            "Segment": list(customer_segments.keys()),
            "Customers": [len(segment) for segment in customer_segments.values()],
        }
    )
    figure = px.bar(
        data,
        x="Segment",
        y="Customers",
        title="Customer Segments",
        color="Segment",
        color_discrete_sequence=["#2563EB", "#14243A", "#94A3B8"],
    )
    figure.update_layout(template="plotly_white", showlegend=False)
    return figure


def plotly_product_ranking(product_values, metric_label, title):
    return _plotly_ranked_bar(product_values, "Product ID", metric_label, title)


def plotly_top_customers(customer_values):
    return _plotly_ranked_bar(
        customer_values,
        "Customer",
        "Total Spending (TL)",
        "Top Customers by Spending",
    )





