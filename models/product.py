class Product:

    def __init__(
        self,
        product_id,
        product_name,
        category,
        unit_cost,
        selling_price,
        stock_quantity,
        minimum_stock
    ):
        if not isinstance(product_name, str) or not product_name.strip():
            raise ValueError("Ürün adı boş olamaz.")

        if unit_cost < 0:
            raise ValueError("Maliyet negatif olamaz.")

        if selling_price < 0:
            raise ValueError("Satış fiyatı negatif olamaz.")

        if not isinstance(stock_quantity, int) or stock_quantity < 0:
            raise ValueError("Stok miktarı negatif olmayan tam sayı olmalıdır.")

        if not isinstance(minimum_stock, int) or minimum_stock < 0:
            raise ValueError("Minimum stok negatif olmayan tam sayı olmalıdır.")
        
        self.product_id = product_id
        self.product_name = product_name
        self.category = category
        self.unit_cost = unit_cost
        self.selling_price = selling_price
        self.stock_quantity = stock_quantity
        self.minimum_stock = minimum_stock
    
    def calculate_profit(self):
        return self.selling_price - self.unit_cost

    def calculate_profit_margin(self):
        if self.selling_price == 0:
            return 0

        return (self.calculate_profit() / self.selling_price) * 100

    def is_low_stock(self):
        return self.stock_quantity <= self.minimum_stock

    def is_out_of_stock(self):
        return self.stock_quantity == 0

    def get_product_info(self):
        return {
            "product_id": self.product_id,
            "product_name": self.product_name,
            "category": self.category,
            "unit_cost": self.unit_cost,
            "selling_price": self.selling_price,
            "stock_quantity": self.stock_quantity,
            "minimum_stock": self.minimum_stock
        }
