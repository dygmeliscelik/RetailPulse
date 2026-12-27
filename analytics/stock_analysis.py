import pandas as pd

class StockAnalyzer:
    def __init__(self, products_df, sales_df):
        self.products = products_df
        self.sales = sales_df
    def get_stock_status(self):
        self.products["stock_status"] = "In Stock"
        self.products.loc[self.products["stock_quantity"] == 0, "stock_status"] = "Out of Stock"
        self.products.loc[(self.products["stock_quantity"] > 0) & (self.products["stock_quantity"] <= self.products["minimum_stock"]),
                          "stock_status"] = "Critical"
        return self.products

    def get_out_of_stock_products(self):
        return self.products.loc[self.products["stock_status"] == "Out of Stock"]
            
    def get_critical_stock_products(self):
        return self.products.loc[self.products["stock_status"] == "Critical"]
    def get_available_products(self):
        return self.products.loc[self.products["stock_status"] == "In Stock"]
    def get_total_inventory_value(self):
        return (self.products["stock_quantity"] * self.products["unit_cost"].sum())
    def get_stock_status_distribution(self):
        return self.products["stock_status"].value_counts()
    def get_reorder_suggestions(self):
        reorder_products = self.products.loc[
    self.products["stock_status"] == "Critical"
        ]
        return reorder_products
    def get_stock_depletion_estimate(self):
        self.sales["sale_date"] = pd.to_datetime(self.sales["sale_date"])
        last_date = self.sales["sale_date"].max()
        start_date = last_date - pd.Timedelta(days=29)
        last_30_days = self.sales[
    (self.sales["sale_date"] >= start_date) &
    (self.sales["sale_date"] <= last_date)
]
        daily_sales = last_30_days.groupby("product_id")["quantity"].sum() / 30
        self.products["daily_average_sales"] = self.products["product_id"].map(daily_sales)
        self.products["daily_average_sales"] = self.products["daily_average_sales"].fillna(0)
        self.products["estimated_stock_days"] = (
    self.products["stock_quantity"] /
    self.products["daily_average_sales"].replace(0, float("nan"))
)
        return self.products

  

