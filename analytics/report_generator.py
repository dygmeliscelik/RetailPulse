
import pandas as pd

class ReportGenerator:

    def create_sales_report(self, sales_data):
        sales_report = sales_data.loc[:, [
    "order_id",
    "sale_date",
    "product_id",
    "quantity",
    "unit_price",
    "net_revenue",
    "total_cost",
    "profit"
]].copy()
        return sales_report

    def save_report(self, report_data, file_name):

        report_data.to_csv(
        f"reports/{file_name}",
        index=False
    )

    def create_product_report(self, product_data):
        product_report = product_data[["product_id", "product_name", "category", "quantity_sold", "net_revenue", "profit", "profit_margin"]].copy()
        return product_report
    def create_inventory_report(self, inventory_data):
        inventory_report = inventory_data[["product_id", "product_name", "stock_quantity", "minimum_stock", "stock_status", "daily_average_sales", "estimated_stock_days"]].copy()
        return inventory_report
    def create_customer_report(self, customer_data):
        customer_report = customer_data.copy[["customer_id", "total_spending", "order_count", "active", "repeat_customer"]].copy()
        return customer_report
    def create_business_insights_report(self, business_insights):
        business_report = pd.DataFrame(business_insights)
        return business_report
    def generate_all_reports(self, sales_data, product_performance_data, inventory_data, customer_data, business_insights):
        sales_report = self.create_sales_report(sales_data)
        product_report = self.create_product_report(product_performance_data)
        inventory_report = self.create_inventory_report(inventory_data)
        customer_report = self.create_customer_report(customer_data)
        business_report = self.create_business_insights_report(business_insights)

        self.save_report(sales_report, "sales_report.csv")
        self.save_report(product_report, "product_report.csv")
        self.save_report(inventory_report, "inventory_report.csv")
        self.save_report(customer_report, "customer_report.csv")
        self.save_report(business_report, "business_insights.csv")

    
