
class BusinessInsights:
    def __init__(self, stock_analyzer, product_analyzer, sales_analyzer):
        self.stock_analyzer = stock_analyzer
        self.product_analyzer = product_analyzer
        self.sales_analyzer = sales_analyzer
        self.recommendations = []

    def check_stock(self, stock_data):
        out_of_stock = stock_data[
            stock_data["stock_quantity"] == 0
        ]

        for _, product in out_of_stock.iterrows():
            self.recommendations.append({
                "title": "Stok tükendi",
                "description": f"{product['product_name']} ürününün stok miktarı sıfır.",
                "priority": "Yüksek",
                "category": "Stok",
                "related_product": product["product_name"],
                "action": "Ürün için yeniden stok siparişi oluştur."
            })

    def check_stock_duration(self, stock_data):
        low_stock = stock_data[
            (stock_data["estimated_stock_days"] < 7) &
            (stock_data["stock_quantity"] > 0)
        ]

        for _, product in low_stock.iterrows():
            self.recommendations.append({
                "title": "Stok tükenme riski",
                "description": (
                    f"{product['product_name']} ürününün mevcut satış hızına "
                    f"göre yaklaşık {product['estimated_stock_days']:.1f} günlük stoğu bulunuyor."
                ),
                "priority": "Yüksek",
                "category": "Stok",
                "related_product": product["product_name"],
                "action": "Satın alma sürecini planla."
            })

    def check_monthly_revenue(self):
        self.sales_analyzer.calculate_month()
        monthly_growth = self.sales_analyzer.get_monthly_growth()
        valid_growth = monthly_growth.dropna()

        if not valid_growth.empty:
            growth_rate = valid_growth.iloc[-1]

            if growth_rate < -10:
                self.recommendations.append({
                    "title": "Satış performansı düştü",
                    "description": (
                        f"Aylık toplam gelir önceki aya göre "
                        f"%{abs(growth_rate):.1f} azaldı."
                    ),
                    "priority": "Yüksek",
                    "category": "Satış",
                    "related_product": None,
                    "action": "Satış performansını ve gelir düşüşünün nedenlerini incele."
                })

    def check_product_profit(self, performance):
        loss_products = performance[
            performance["profit"] < 0
        ]

        for _, product in loss_products.iterrows():
            self.recommendations.append({
                "title": "Negatif ürün kârı",
                "description": (
                    f"{product['product_name']} ürününün toplam kârı "
                    f"{product['profit']:.2f} TL zarar gösteriyor."
                ),
                "priority": "Yüksek",
                "category": "Kârlılık",
                "related_product": product["product_name"],
                "action": "Ürünün fiyat ve maliyetlerini kontrol et."
            })

    def check_product_sales(self, stock_data):
        unsold_products = stock_data[
            stock_data["daily_average_sales"] == 0
        ]

        for _, product in unsold_products.iterrows():
            self.recommendations.append({
                "title": "Satış yapılmayan ürün",
                "description": (
                    f"{product['product_name']} ürününün son 30 günlük "
                    "analiz döneminde satışı gerçekleşmedi."
                ),
                "priority": "Orta",
                "category": "Satış",
                "related_product": product["product_name"],
                "action": "Ürün performansını değerlendir."
            })

    def check_category_margin(self):
        category_margins = (
            self.product_analyzer.get_top_category_profit_margin()
        )

        for category, margin in category_margins.items():
            if margin < 10:
                self.recommendations.append({
                    "title": "Düşük kâr marjı",
                    "description": (
                        f"{category} kategorisinin kâr marjı "
                        f"%{margin:.1f} seviyesinde."
                    ),
                    "priority": "Orta",
                    "category": "Kârlılık",
                    "related_product": None,
                    "action": "Kategori maliyetlerini ve fiyatlandırmayı incele."
                })

    def generate_recommendations(self):
        self.recommendations = []

        stock_data = self.stock_analyzer.get_stock_depletion_estimate()
        performance = self.product_analyzer.get_product_performance()

        self.check_stock(stock_data)
        self.check_stock_duration(stock_data)
        self.check_monthly_revenue()
        self.check_product_profit(performance)
        self.check_product_sales(stock_data)
        self.check_category_margin()

        return self.recommendations

            