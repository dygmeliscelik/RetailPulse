import pandas as pd
class CustomerAnalyzer:
    def __init__(self, customers_df):
        self.customers = customers_df
    def get_total_customers(self):
        return len(self.customers)
    def get_purchasing_customer_count(self, sales_df):
        return sales_df["customer_id"].nunique()
    def get_average_spending_per_customer(self, sales_df):
        customer_count = sales_df["customer_id"].nunique()
        if customer_count == 0:
            return 0
        return sales_df["net_revenue"].sum() / customer_count

    def get_repeat_customer_rate(self, sales_df):
        purchasing_customer_count = self.get_purchasing_customer_count(sales_df)
        if purchasing_customer_count == 0:
            return 0
        repeat_customer_count = len(self.get_repeat_customers(sales_df))
        return (repeat_customer_count / purchasing_customer_count) * 100

    def get_customer_performance(self, sales_df):
        if sales_df.empty:
            customer_activity = pd.DataFrame(
                columns=["customer_id", "total_spending", "order_count"]
            )
        else:
            customer_activity = (
                sales_df.groupby("customer_id")
                .agg(
                    total_spending=("net_revenue", "sum"),
                    order_count=("order_id", "nunique"),
                )
                .reset_index()
            )

        performance = self.customers.merge(
            customer_activity, on="customer_id", how="left"
        )
        performance[["total_spending", "order_count"]] = performance[
            ["total_spending", "order_count"]
        ].fillna(0)
        performance["active"] = performance["order_count"] > 0
        performance["repeat_customer"] = performance["order_count"] > 1
        return performance
    
    def get_top_valuable_customers(self, sales_df):
        return sales_df.groupby("customer_id")["net_revenue"].sum().sort_values(ascending=False).head(10)
    def get_top_frequent_customers(self, sales_df):
        return sales_df.groupby("customer_id")["order_id"].nunique().sort_values(ascending=False).head(10)
    def get_one_time_customers(self, sales_df):
        order_counts = sales_df.groupby("customer_id")["order_id"].nunique()
        return order_counts.loc[order_counts == 1]
    def get_repeat_customers(self, sales_df):
        order_counts = sales_df.groupby("customer_id")["order_id"].nunique()
        return order_counts.loc[order_counts > 1]
    def get_customer_distribution_by_city(self, sales_df):
        return sales_df.groupby("city")["customer_id"].nunique()
    def get_revenue_by_customer_type(self, sales_df):
        merged_data = sales_df.merge(self.customers, on="customer_id")
        return merged_data.groupby("segment")["net_revenue"].sum()
    def get_recent_customers(self, sales_df):
        sales_df["sale_date"] = pd.to_datetime(sales_df["sale_date"])
        last_date = sales_df["sale_date"].max()
        start_date = last_date - pd.Timedelta(days=29)

        recent_sales = sales_df[
        (sales_df["sale_date"] >= start_date) &
        (sales_df["sale_date"] <= last_date)
        ]
        return recent_sales["customer_id"].unique()
    def get_customer_segments(self, sales_df):
        
        customer_spending = sales_df.groupby("customer_id")["net_revenue"].sum()
        premium = customer_spending.loc[customer_spending >=10000]
        regular = customer_spending.loc[(customer_spending >= 3000) & (customer_spending < 10000)]
        standard = customer_spending.loc[customer_spending < 3000]
        return {
    "Premium": premium,
    "Regular": regular,
    "Standard": standard
}



    
    

        

