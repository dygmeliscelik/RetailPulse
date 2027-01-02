import pandas as pd
class ProductAnalyzer:
    def __init__(self, sales_df, products_df):
        self.sales = sales_df
        self.products = products_df

    def get_top_selling_products(self):
        return self.sales.groupby("product_id")["quantity"].sum().sort_values(ascending=False).head(10)

    def get_product_performance(self):
        product_sales = self.sales.groupby("product_id").agg(
            quantity_sold=("quantity", "sum"),
            net_revenue=("net_revenue", "sum"),
            profit=("profit", "sum"),
        ).reset_index()
        performance = self.products[
            ["product_id", "product_name", "category"]
        ].merge(product_sales, on="product_id", how="left")
        performance[["quantity_sold", "net_revenue", "profit"]] = performance[
            ["quantity_sold", "net_revenue", "profit"]
        ].fillna(0)

        nonzero_revenue = performance["net_revenue"].where(
            performance["net_revenue"] != 0
        )
        performance["profit_margin"] = (
            performance["profit"].div(nonzero_revenue).mul(100).fillna(0)
        )
        return performance

    def get_least_selling_products(self):
        return self.sales.groupby("product_id")["quantity"].sum().sort_values(ascending=True).head(10)
    
    def get_top_revenue_products(self):
        return self.sales.groupby("product_id")["net_revenue"].sum().sort_values(ascending=False).head(10)
    def get_top_profit_products(self):
        return self.sales.groupby("product_id")["profit"].sum().sort_values(ascending=False).head(10)
    def get_loss_products(self):
        product_profit = self.sales.groupby("product_id")["profit"].sum()
        return product_profit[product_profit < 0]
    def get_top_category_revenue(self):
        merged_data = self.sales.merge(self.products.drop(columns=["unit_cost", "unit_price"]), on="product_id")
        return merged_data.groupby("category")["net_revenue"].sum().sort_values(ascending=False)
    def get_category_revenue_profit(self):
        merged_data = self.sales.merge(self.products.drop(columns=["unit_cost", "unit_price"]), on="product_id")
        category_data = merged_data.groupby("category")[["net_revenue", "profit"]].sum()
        return category_data


    def get_top_category_quantity(self):
        merged_data = self.sales.merge(self.products.drop(columns=["unit_cost", "unit_price"]), on="product_id")
        return merged_data.groupby("category")["quantity"].sum().sort_values(ascending=False)


    def get_top_category_profit_margin(self):
        merged_data = self.sales.merge(self.products.drop(columns=["unit_cost", "unit_price"]), on="product_id")
        category_data = merged_data.groupby("category")[["profit", "net_revenue"]].sum()
        category_data["profit_margin"] = (category_data["profit"] / category_data["net_revenue"]) * 100
        return category_data["profit_margin"].sort_values(ascending=False)
    def get_top_discounted_products(self):
        return self.sales.groupby("product_id")["discount_amount"].sum().sort_values(ascending=False)
    def get_unsold_products(self):
        merged_data = self.products.merge(self.sales, on="product_id", how="left", indicator=True)
        return merged_data.loc[merged_data["_merge"] == "left_only"]
    
        
