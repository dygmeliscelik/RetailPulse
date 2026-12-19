"""Create a deterministic, fully synthetic RetailPulse retail dataset.

Run from any directory with: python scripts/generate_synthetic_data.py
Only the Python standard library is required.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261126
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

CATEGORIES = {
    "Elektronik": (250, 18000),
    "Giyim": (120, 3500),
    "Ev ve Yaşam": (180, 8500),
    "Kozmetik": (60, 1800),
    "Spor": (140, 6500),
    "Gıda": (20, 900),
}
CITIES = [
    "İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Adana",
    "Konya", "Gaziantep", "Mersin", "Kayseri", "Eskişehir", "Samsun",
]
FIRST_NAMES = ["Aylin", "Mehmet", "Zeynep", "Emre", "Elif", "Can", "Derya", "Mert", "Ece", "Burak", "Selin", "Deniz", "Onur", "Aslı", "Kerem", "İrem", "Bora", "Ceren"]
LAST_NAMES = ["Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Yıldız", "Öztürk", "Aydın", "Arslan", "Doğan", "Kılıç", "Aslan", "Kurt", "Koç", "Polat"]
PRODUCT_WORDS = {
    "Elektronik": ["Kablosuz Kulaklık", "Akıllı Saat", "Bluetooth Hoparlör", "Tablet", "Monitör", "Klavye", "Powerbank", "Web Kamera"],
    "Giyim": ["Pamuklu Tişört", "Jean Pantolon", "Kapüşonlu Sweatshirt", "Mont", "Spor Ayakkabı", "Elbise", "Gömlek", "Çorap Seti"],
    "Ev ve Yaşam": ["Kahve Makinesi", "Masa Lambası", "Nevresim Takımı", "Tava Seti", "Saklama Kabı", "Havlu Seti", "Dekoratif Vazo", "Su Isıtıcısı"],
    "Kozmetik": ["Nemlendirici Krem", "Güneş Koruyucu", "Şampuan", "Cilt Serumu", "Parfüm", "El Bakım Seti", "Yüz Temizleme Jeli", "Maskara"],
    "Spor": ["Yoga Matı", "Dambıl Seti", "Koşu Ayakkabısı", "Suluk", "Pilates Bandı", "Spor Çantası", "Futbol Topu", "Atlama İpi"],
    "Gıda": ["Filtre Kahve 500 g", "Zeytinyağı 1 L", "Kuru Meyve Paketi", "Bal 450 g", "Bitki Çayı", "Kuruyemiş Karışımı", "Makarna Paketi", "Protein Bar"],
}
MONTH_WEIGHTS = [7, 7, 8, 8, 9, 10, 11, 10, 9, 10, 11]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def make_products(rng: random.Random) -> list[dict]:
    rows = []
    categories = list(CATEGORIES)
    for number in range(1, 121):
        category = categories[(number - 1) % len(categories)]
        low, high = CATEGORIES[category]
        cost = round(rng.uniform(low, high), 2)
        margin = rng.uniform(1.22, 1.85)
        price = round(cost * margin / 10) * 10 - 0.01
        minimum = rng.randint(5, 24)
        # Include sold-out and below-minimum inventory in a deterministic pattern.
        if number in {7, 29, 54, 83, 108}:
            stock = 0
        elif number % 9 == 0:
            stock = rng.randint(1, minimum - 1)
        else:
            stock = rng.randint(minimum, minimum * 8)
        label = PRODUCT_WORDS[category][(number - 1) // len(categories) % len(PRODUCT_WORDS[category])]
        rows.append({
            "product_id": f"P{number:04d}",
            "product_name": f"{label} Model {number:03d}",
            "category": category,
            "unit_cost": f"{cost:.2f}",
            "unit_price": f"{price:.2f}",
            "stock_quantity": stock,
            "minimum_stock": minimum,
        })
    return rows


def make_customers(rng: random.Random) -> list[dict]:
    rows = []
    segments = ["Standart", "Sadık", "Kurumsal"]
    for number in range(1, 801):
        joined = date(2022, 1, 1) + timedelta(days=rng.randint(0, 1795))
        rows.append({
            "customer_id": f"C{number:05d}",
            "customer_name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "segment": rng.choices(segments, weights=[68, 27, 5])[0],
            "city": rng.choice(CITIES),
            "join_date": joined.isoformat(),
        })
    return rows


def make_sales(rng: random.Random, products: list[dict], customers: list[dict]) -> list[dict]:
    product_by_id = {row["product_id"]: row for row in products}
    customer_by_id = {row["customer_id"]: row for row in customers}
    customer_ids = list(customer_by_id)
    product_ids = list(product_by_id)
    payment_methods = ["Kredi Kartı", "Banka Kartı", "Dijital Cüzdan", "Kapıda Ödeme"]
    rows = []
    order_no = 1
    line_no = 1

    # 1,800 orders averaging 3-4 lines provide well over 5,000 sale rows.
    for _ in range(1800):
        month = rng.choices(range(1, 12), weights=MONTH_WEIGHTS)[0]
        start = date(2026, month, 1)
        next_month = date(2027, 1, 1) if month == 12 else date(2026, month + 1, 1)
        day = start + timedelta(days=rng.randrange((next_month - start).days))
        customer_id = rng.choices(customer_ids, weights=[1.8 if int(cid[1:]) <= 300 else 1 for cid in customer_ids])[0]
        customer = customer_by_id[customer_id]
        order_id = f"O{order_no:06d}"
        order_no += 1
        line_count = rng.choices([1, 2, 3, 4, 5], weights=[8, 22, 32, 25, 13])[0]
        for product_id in rng.sample(product_ids, line_count):
            product = product_by_id[product_id]
            discount = rng.choices([0, 0.05, 0.10, 0.15, 0.20, 0.25], weights=[30, 16, 23, 16, 11, 4])[0]
            quantity = rng.choices([1, 2, 3, 4, 5], weights=[48, 28, 14, 7, 3])[0]
            rows.append({
                "sale_id": f"S{line_no:07d}",
                "order_id": order_id,
                "sale_date": day.isoformat(),
                "product_id": product_id,
                "customer_id": customer_id,
                "quantity": quantity,
                "unit_price": product["unit_price"],
                "discount_rate": f"{discount:.2f}",
                "unit_cost": product["unit_cost"],
                "city": customer["city"],
                "payment_method": rng.choice(payment_methods),
            })
            line_no += 1
    return rows


def make_dirty_sales(rng: random.Random, clean_rows: list[dict]) -> list[dict]:
    rows = [row.copy() for row in clean_rows]
    # Add a fixed, auditable amount of common cleaning-practice issues.
    for index in range(0, min(100, len(rows)), 10):
        rows[index]["customer_id"] = ""
    for index in range(5, min(100, len(rows)), 10):
        rows[index]["quantity"] = ""
    for index in range(2, min(100, len(rows)), 10):
        rows[index]["sale_date"] = "2026-02-30"
    for index in range(3, min(100, len(rows)), 10):
        rows[index]["quantity"] = -abs(int(rows[index]["quantity"]))
    # Deliberately duplicate complete rows while retaining their original sale_id.
    duplicate_indices = rng.sample(range(len(rows)), 40)
    rows.extend(rows[index].copy() for index in duplicate_indices)
    return rows


def main() -> None:
    rng = random.Random(SEED)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    products = make_products(rng)
    customers = make_customers(rng)
    sales = make_sales(rng, products, customers)
    dirty_rng = random.Random(SEED + 1)
    dirty_sales = make_dirty_sales(dirty_rng, sales)

    write_csv(DATA_DIR / "products.csv", ["product_id", "product_name", "category", "unit_cost", "unit_price", "stock_quantity", "minimum_stock"], products)
    write_csv(DATA_DIR / "customers.csv", ["customer_id", "customer_name", "segment", "city", "join_date"], customers)
    sales_columns = ["sale_id", "order_id", "sale_date", "product_id", "customer_id", "quantity", "unit_price", "discount_rate", "unit_cost", "city", "payment_method"]
    write_csv(DATA_DIR / "sales.csv", sales_columns, sales)
    write_csv(DATA_DIR / "sales_dirty.csv", sales_columns, dirty_sales)
    print(f"Üretildi: {len(products)} ürün, {len(customers)} müşteri, {len(sales)} satış satırı, {len(dirty_sales)} kirli satış satırı")


if __name__ == "__main__":
    main()
