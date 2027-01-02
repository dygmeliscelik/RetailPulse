import pandas as pd
class DataManager:

    def load_sales(self):
        sales = pd.read_csv("data/sales.csv")
        return sales

    def load_products(self):
        products = pd.read_csv("data/products.csv")
        return products

    def load_customers(self):
        customers = pd.read_csv("data/customers.csv")
        return customers

    def validate_columns(self, sales, products, customers):
        sales_columns = ["sale_id","order_id","sale_date", "product_id","customer_id","quantity", "unit_price","discount_rate","unit_cost","city","payment_method"]
        products_columns = ["product_id","product_name","category", "unit_cost", "unit_price","stock_quantity","minimum_stock"]
        customers_columns = ["customer_id","customer_name","segment","city", "join_date"]

        if not all(column in sales.columns for column in sales_columns):
            raise ValueError("Satış dosyasında eksik sütun var.")

        if not all(column in products.columns for column in products_columns):
            raise ValueError("Ürün dosyasında eksik sütun var.")

        if not all(column in customers.columns for column in customers_columns):
            raise ValueError("Müşteri dosyasında eksik sütun var.")

        return True
    def validate_data_types(self, data, numeric_columns):
        invalid_columns = []

        for column in numeric_columns:
            if column in data.columns:
                invalid_values = pd.to_numeric(
                    data[column], errors="coerce"
                ).isna() & data[column].notna()

                if invalid_values.any():
                    invalid_columns.append(column)

        return invalid_columns
    def validate_date_types(self, data, date_columns):
        invalid_columns = []

        for column in date_columns:
            if column in data.columns:
                converted_dates = pd.to_datetime(
                data[column], errors="coerce"
            )

            invalid_values = (
                converted_dates.isna() & data[column].notna()
            )

            if invalid_values.any():
                invalid_columns.append(column)

        return invalid_columns
    
    def validate_records(self, sales, products, customers):
        invalid_records = {}

    
        invalid_records["sales"] = sales[
            (sales["quantity"] <= 0) |
            (sales["unit_price"] < 0) |
            (sales["unit_cost"] < 0) |
            (sales["discount_rate"] < 0) |
            (sales["discount_rate"] > 1) |
            (pd.to_datetime(sales["sale_date"], errors="coerce").isna())
    ]

    
        invalid_records["products"] = products[
            (products["unit_cost"] < 0) |
            (products["unit_price"] < 0) |
            (products["stock_quantity"] < 0) |
            (products["minimum_stock"] < 0)
    ]

    
        invalid_records["customers"] = customers[
            customers["customer_id"].isna() |
            customers["customer_name"].isna() |
            customers["segment"].isna() |
            (pd.to_datetime(customers["join_date"], errors="coerce").isna())
    ]

        return invalid_records
    
    def check_duplicates(self, sales, products, customers):
        return {
            "sales": sales[sales.duplicated()],
            "products": products[products.duplicated()],
            "customers": customers[customers.duplicated()]
    }


    def check_missing_values(self,sales, products, customers):
        return {
        "sales": sales.isnull().sum(),
        "products": products.isnull().sum(),
        "customers": customers.isnull().sum()
    }
    def clean_sales_data(self):
        sales = pd.read_csv("data/sales_dirty.csv")
        initial_count = len(sales)
        missing_count = sales.isnull().any(axis=1).sum()

        sales["sale_date"] = pd.to_datetime(
        sales["sale_date"], errors="coerce"
    )
        invalid_dates = sales[sales["sale_date"].isna()]
        invalid_date_count = len(invalid_dates)
        invalid_quantity = sales[sales["quantity"] <= 0]
        negative_quantity_count = len(invalid_quantity)
        invalid_prices = sales[
    (sales["unit_price"] < 0) |
    (sales["unit_cost"] < 0)
]
        invalid_discounts = sales[
    (sales["discount_rate"] < 0) |
    (sales["discount_rate"] > 1)
]
        invalid_ids = sales[
    sales["product_id"].isna() |
    sales["customer_id"].isna()
]
        duplicate_sales = sales[sales.duplicated()]
        duplicate_count = len(duplicate_sales)
        products = self.load_products()
        customers = self.load_customers()
        invalid_products = sales[~sales["product_id"].isin(products["product_id"])]

        invalid_customers = sales[~sales["customer_id"].isin(customers["customer_id"])]
        invalid_records = pd.concat([
    invalid_dates,
    invalid_quantity,
    invalid_prices,
    invalid_discounts,
    invalid_ids,
    duplicate_sales,
    invalid_products,
    invalid_customers
    ])
        invalid_records = invalid_records[
            ~invalid_records.index.duplicated(keep="first")
        ]
        invalid_count = len(invalid_records)
        clean_sales = sales.drop(index=invalid_records.index)
        clean_count = len(clean_sales)
        clean_sales.to_csv("data/sales_clean.csv", index=False)
        return {
    "Başlangıç kayıt sayısı": initial_count,
    "Eksik değerli kayıtlar": missing_count,
    "Geçersiz tarihli kayıtlar": invalid_date_count,
    "Negatif miktarlı kayıtlar": negative_quantity_count,
    "Tekrarlanan kayıtlar": duplicate_count,
    "Temiz kayıt sayısı": clean_count
}
    def merge_data(self):
        sales = pd.read_csv("data/sales_clean.csv")
        products = self.load_products()
        customers = self.load_customers()

        merged_data = sales.merge(products, on="product_id")
        merged_data = merged_data.merge(customers, on="customer_id")

        return merged_data

    def get_data_summary(self):
        sales = self.load_sales()
        products = self.load_products()
        customers = self.load_customers()

        return {
        "Satış verisi": sales.shape,
        "Ürün verisi": products.shape,
        "Müşteri verisi": customers.shape
    }
    def separate_valid_records(self, data, invalid_records):
        valid_data = data.drop(index=invalid_records.index)

        return valid_data, invalid_records
