import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from models.data_manager import DataManager

# DataManager nesnesini oluştur
data_manager = DataManager()

# CSV dosyalarını yükle
sales = data_manager.load_sales()
products = data_manager.load_products()
customers = data_manager.load_customers()

print("========== SAYISAL VERİ TİPİ KONTROLÜ ==========")

# Satış verisi
print("Satış:", data_manager.validate_data_types(
    sales,
    ["quantity", "unit_price", "discount_rate", "unit_cost"]
))

# Ürün verisi
print("Ürün:", data_manager.validate_data_types(
    products,
    ["unit_cost", "unit_price", "stock_quantity", "minimum_stock"]
))

print("\n========== TARİH KONTROLÜ ==========")

# Satış tarihi
print("Satış tarihi:", data_manager.validate_date_types(
    sales,
    ["sale_date"]
))

# Müşteri kayıt tarihi
print("Müşteri tarihi:", data_manager.validate_date_types(
    customers,
    ["join_date"]
))

print("\n========== EKSİK DEĞER KONTROLÜ ==========")

missing_values = data_manager.check_missing_values(
    sales,
    products,
    customers
)

for file_name, missing in missing_values.items():
    print(f"\n{file_name.upper()}:")

    missing_columns = missing[missing > 0]

    if missing_columns.empty:
        print("Eksik değer bulunamadı.")
    else:
        print(missing_columns)

print("\n========== TEST TAMAMLANDI ==========")


print("\n========== GEÇERSİZ KAYIT KONTROLÜ ==========")

invalid_records = data_manager.validate_records(
    sales, products, customers
)

for file_name, records in invalid_records.items():
    print(f"{file_name}: {len(records)} geçersiz kayıt")

print("\n========== TEKRARLANAN KAYIT KONTROLÜ ==========")

duplicates = data_manager.check_duplicates(
    sales, products, customers
)

for file_name, data in [
    ("sales", sales),
    ("products", products),
    ("customers", customers)
]:
    valid_data, invalid_data = data_manager.separate_valid_records(
        data, invalid_records[file_name]
    )

    print(f"\n{file_name.upper()}")
    print("Geçerli kayıt:", len(valid_data))
    print("Hatalı kayıt:", len(invalid_data))

