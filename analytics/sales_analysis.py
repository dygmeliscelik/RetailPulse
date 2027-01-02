import pandas as pd


class SalesAnalyzer:

    def __init__(self, sales_df):
        self.sales = sales_df
        self.sales["sale_date"] = pd.to_datetime(self.sales["sale_date"])

    def calculate_revenue(self):
        self.sales["gross_revenue"] = (
            self.sales["quantity"] * self.sales["unit_price"])

        return self.sales
    def calculate_discount(self):
        self.sales["discount_amount"] = (
            self.sales["gross_revenue"] * self.sales["discount_rate"]
        )
        return self.sales

    def calculate_net_revenue(self):
        self.sales["net_revenue"] = (
            self.sales["gross_revenue"] - self.sales["discount_amount"]
        )
        return self.sales
    def calculate_total_cost(self):
        self.sales["total_cost"] = (
            self.sales["quantity"] * self.sales["unit_cost"]
        )
        return self.sales
    def calculate_profit(self):
        self.sales["profit"]= (
            self.sales["net_revenue"] - self.sales["total_cost"]
        )
        return self.sales
    def calculate_year(self):
        self.sales["year"] = self.sales["sale_date"].dt.year
        return self.sales
    def calculate_month(self):
        self.sales["month"] = self.sales["sale_date"].dt.month
        return self.sales
    def calculate_day(self):
        self.sales["day"] = self.sales["sale_date"].dt.day
        return self.sales
    def get_total_revenue(self):
        return self.sales["net_revenue"].sum()

    def get_total_profit(self):
        return self.sales["profit"].sum()
    def get_total_orders(self):
        return self.sales["order_id"].nunique()
    def get_total_quantity(self):
        return self.sales["quantity"].sum()
    def get_average_order_value(self):
        total_orders = self.get_total_orders()
        if total_orders == 0:
            return 0
        return self.get_total_revenue() / total_orders
    def get_order_values(self):
        order_values = self.sales.groupby("order_id")["net_revenue"].sum()
        return order_values
    def get_monthly_sales(self):
        monthly_sales = self.sales.groupby("month")["net_revenue"].sum()
        return monthly_sales
    def get_daily_sales(self):
        return self.sales.groupby("sale_date")["net_revenue"].sum()
    def get_city_sales(self):
        return self.sales.groupby("city")["net_revenue"].sum()
    def get_payment_distribution(self):
        return self.sales["payment_method"].value_counts()
    def get_monthly_growth(self):
        monthly_sales = self.get_monthly_sales()
        return monthly_sales.pct_change() * 100
    
