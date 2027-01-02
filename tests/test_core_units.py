import pandas as pd
import pytest

from analytics.sales_analysis import SalesAnalyzer
from analytics.stock_analysis import StockAnalyzer
from models.data_manager import DataManager
from models.product import Product


def make_product(**overrides):
    values = {
        "product_id": "P-1",
        "product_name": "Kupa",
        "category": "Ev",
        "unit_cost": 60,
        "selling_price": 100,
        "stock_quantity": 8,
        "minimum_stock": 3,
    }
    values.update(overrides)
    return Product(**values)


def make_sales_frame():
    return pd.DataFrame(
        {
            "sale_date": ["2026-01-03", "2026-01-03", "2026-02-01"],
            "order_id": ["O-1", "O-1", "O-2"],
            "product_id": ["P-1", "P-1", "P-2"],
            "quantity": [2, 1, 3],
            "unit_price": [100, 100, 50],
            "discount_rate": [0.10, 0.10, 0.0],
            "unit_cost": [60, 60, 20],
            "net_revenue": [180, 90, 150],
            "profit": [60, 30, 90],
            "city": ["Ankara", "Ankara", "Izmir"],
            "payment_method": ["Kart", "Kart", "Nakit"],
        }
    )


def test_product_calculates_profit_and_margin():
    product = make_product()

    assert product.calculate_profit() == 40
    assert product.calculate_profit_margin() == 40


def test_product_zero_selling_price_has_zero_margin():
    product = make_product(unit_cost=0, selling_price=0)

    assert product.calculate_profit_margin() == 0


@pytest.mark.parametrize(
    "stock_quantity, expected_low, expected_out",
    [(3, True, False), (8, False, False), (0, True, True)],
)
def test_product_stock_flags(stock_quantity, expected_low, expected_out):
    product = make_product(stock_quantity=stock_quantity)

    assert product.is_low_stock() is expected_low
    assert product.is_out_of_stock() is expected_out


def test_product_rejects_blank_name():
    with pytest.raises(ValueError):
        make_product(product_name="   ")


def test_sales_analyzer_calculates_revenue_and_order_metrics():
    analyzer = SalesAnalyzer(make_sales_frame())
    analyzer.calculate_revenue()
    analyzer.calculate_discount()
    analyzer.calculate_net_revenue()
    analyzer.calculate_total_cost()
    analyzer.calculate_profit()

    assert analyzer.get_total_orders() == 2
    assert analyzer.get_total_quantity() == 6
    assert analyzer.get_total_revenue() == pytest.approx(420)
    assert analyzer.get_total_profit() == pytest.approx(180)
    assert analyzer.get_average_order_value() == pytest.approx(210)


def test_sales_analyzer_groups_revenue_by_city():
    analyzer = SalesAnalyzer(make_sales_frame())

    city_sales = analyzer.get_city_sales()

    assert city_sales.to_dict() == {"Ankara": 270, "Izmir": 150}


def test_stock_analyzer_classifies_stock_levels_and_values_inventory():
    products = pd.DataFrame(
        {
            "product_id": ["P-1", "P-2", "P-3"],
            "stock_quantity": [8, 3, 0],
            "minimum_stock": [3, 3, 2],
            "unit_cost": [60, 20, 5],
        }
    )
    analyzer = StockAnalyzer(products, make_sales_frame())

    result = analyzer.get_stock_status()

    assert result["stock_status"].tolist() == ["In Stock", "Critical", "Out of Stock"]
    assert len(analyzer.get_critical_stock_products()) == 1
    assert len(analyzer.get_out_of_stock_products()) == 1
    assert analyzer.get_total_inventory_value() == 540


def test_data_manager_accepts_valid_column_sets():
    sales = pd.DataFrame(
        columns=["sale_id", "order_id", "sale_date", "product_id", "customer_id", "quantity", "unit_price", "discount_rate", "unit_cost", "city", "payment_method"]
    )
    products = pd.DataFrame(
        columns=["product_id", "product_name", "category", "unit_cost", "unit_price", "stock_quantity", "minimum_stock"]
    )
    customers = pd.DataFrame(
        columns=["customer_id", "customer_name", "segment", "city", "join_date"]
    )

    assert DataManager().validate_columns(sales, products, customers) is True


def test_data_manager_reports_invalid_numeric_values():
    data = pd.DataFrame({"quantity": [2, "bozuk"], "note": ["x", "y"]})

    assert DataManager().validate_data_types(data, ["quantity", "missing"]) == ["quantity"]
def test_product_rejects_negative_unit_cost():
    with pytest.raises(ValueError):
        Product(
            product_id="P999",
            product_name="Test Ürün",
            category="Test",
            unit_cost=-100,
            selling_price=200,
            stock_quantity=10,
            minimum_stock=2
        )
def test_product_rejects_negative_stock():
    with pytest.raises(ValueError):
        Product(
            product_id="P998",
            product_name="Test Ürün",
            category="Test",
            unit_cost=100,
            selling_price=200,
            stock_quantity=-5,
            minimum_stock=2
        )
def test_sales_analyzer_counts_payment_methods():
    sales = pd.DataFrame({
        "sale_date": [
            "2026-01-01",
            "2026-01-02",
            "2026-01-03",
            "2026-01-04",
            "2026-01-05"
        ],
        "payment_method": [
            "Credit Card",
            "Cash",
            "Credit Card",
            "Transfer",
            "Cash"
        ]
    })

    analyzer = SalesAnalyzer(sales)
    result = analyzer.get_payment_distribution()

    assert result.to_dict() == {
        "Credit Card": 2,
        "Cash": 2,
        "Transfer": 1
    }
def test_sales_analyzer_calculates_monthly_sales():
    sales = pd.DataFrame({
        "sale_date": [
            "2026-01-05",
            "2026-01-15",
            "2026-02-10",
            "2026-02-20"
        ],
        "month": [1, 1, 2, 2],
        "net_revenue": [100, 200, 300, 100]
    })

    analyzer = SalesAnalyzer(sales)
    result = analyzer.get_monthly_sales()

    assert result.to_dict() == {
        1: 300,
        2: 400
    }

def test_sales_analyzer_calculates_monthly_growth():
    sales = pd.DataFrame({
        "sale_date": [
            "2026-01-05",
            "2026-02-10"
        ],
        "month": [1, 2],
        "net_revenue": [100, 150]
    })

    analyzer = SalesAnalyzer(sales)
    result = analyzer.get_monthly_growth()

    assert pd.isna(result.loc[1])
    assert result.loc[2] == 50
def test_stock_analyzer_counts_stock_status_distribution():
    products = pd.DataFrame({
        "product_id": ["P001", "P002", "P003", "P004"],
        "stock_quantity": [20, 3, 0, 2],
        "minimum_stock": [5, 5, 5, 5],
        "unit_cost": [100, 100, 100, 100]
    })

    sales = pd.DataFrame({
        "sale_date": ["2026-01-01"],
        "product_id": ["P001"],
        "quantity": [1]
    })

    analyzer = StockAnalyzer(products, sales)

    analyzer.get_stock_status()
    result = analyzer.get_stock_status_distribution()

    assert result.to_dict() == {
        "Critical": 2,
        "In Stock": 1,
        "Out of Stock": 1
    }
def test_stock_analyzer_recommends_only_critical_products():
    products = pd.DataFrame({
        "product_id": ["P001", "P002", "P003", "P004"],
        "stock_quantity": [20, 3, 0, 2],
        "minimum_stock": [5, 5, 5, 5],
        "unit_cost": [100, 100, 100, 100]
    })

    sales = pd.DataFrame({
        "sale_date": ["2026-01-01"],
        "product_id": ["P001"],
        "quantity": [1]
    })

    analyzer = StockAnalyzer(products, sales)

    analyzer.get_stock_status()
    result = analyzer.get_reorder_suggestions()

    assert result["product_id"].tolist() == ["P002", "P004"]
def test_stock_analyzer_calculates_stock_depletion_estimate():
    products = pd.DataFrame({
        "product_id": ["P001", "P002"],
        "stock_quantity": [60, 40],
        "minimum_stock": [5, 5],
        "unit_cost": [100, 100]
    })

    sales = pd.DataFrame({
        "product_id": ["P001", "P001"],
        "sale_date": ["2026-01-10", "2026-01-20"],
        "quantity": [15, 15]
    })

    analyzer = StockAnalyzer(products, sales)
    result = analyzer.get_stock_depletion_estimate()

    assert result.loc[0, "daily_average_sales"] == 1
    assert result.loc[0, "estimated_stock_days"] == 60
    assert result.loc[1, "daily_average_sales"] == 0
    assert pd.isna(result.loc[1, "estimated_stock_days"])
def test_data_manager_rejects_missing_sales_column():
    sales = pd.DataFrame({
        "sale_id": ["S001"],
        "order_id": ["O001"],
        "product_id": ["P001"],
        "unit_price": [100],
        "quantity": [2]
    })

    manager = DataManager()

    with pytest.raises(ValueError):
       manager.validate_columns(
    sales=sales,
    products=manager.load_products(),
    customers=manager.load_customers()
)