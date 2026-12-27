import pandas as pd
class CustomerAnalyzer:
    def __init__(self, customers_df):
        self.customers = customers_df
    def get_total_customers(self):
        return len(self.customers)
    def get_purchasing_customer_count(self, sales_df):
        return sales_df["customer-id"].nunique()
    def get_average_spending_per_customer(self, sales_df):
        return sales_df["net_revenue"].sum() / sales_df["customer_id"].nunique()
    
    def get_top_valuable_customers(self, sales_df):
        return sales_df.groupby("customer_id")["net_revenue"].sum().sort_values(ascending=False).head(10)
    def get_top_frequent_customers(self, sales_df):
        return sales_df.groupby("customer_id")["order_id"].count().sort_values(ascending=False).head(10)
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
        return merged_data.groupby("customer_type")["net_revenue"].sum()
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



    
    

        

