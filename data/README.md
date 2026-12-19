# Sentetik veri seti

Bu klasördeki veri tamamen sentetiktir; gerçek kişi veya gerçek işletme kayıtlarından türetilmemiştir. Veriler `python scripts/generate_synthetic_data.py` komutuyla sabit seed (`20261126`) kullanılarak yeniden üretilebilir. Betik yalnızca Python standart kütüphanesini kullanır.

## Dosyalar

- `sales.csv`: Temiz sentetik satış kalemleri. Her satır bir siparişteki tek bir ürün kalemidir; aynı `order_id` birden fazla satırda bulunabilir.
- `products.csv`: Ürün kataloğu ve mevcut stok bilgisi.
- `customers.csv`: Sentetik müşteri profilleri.
- `sales_dirty.csv`: Temiz satış verisinin kopyası üzerine eklenmiş temizleme alıştırmaları. Bazı müşteri/miktar alanları eksiktir, geçersiz tarihler ve negatif miktarlar vardır, ayrıca 40 tam satır kopyası eklenmiştir.

## Sütun sözlüğü

### `sales.csv` ve `sales_dirty.csv`

| Sütun | Açıklama |
|---|---|
| `sale_id` | Satış kalemi kimliği; temiz dosyada benzersizdir. Kirli dosyadaki bilinçli satır kopyalarında tekrarlanabilir. |
| `order_id` | Sipariş kimliği; bir siparişte birden fazla ürün kalemi olabilir. |
| `sale_date` | Satış tarihi, ISO `YYYY-MM-DD` biçiminde; temiz veride 2026-01-01–2026-11-30 aralığındadır. |
| `product_id` | `products.csv` içindeki ürün kimliğine referans. |
| `customer_id` | `customers.csv` içindeki müşteri kimliğine referans. Kirli dosyada bazı değerler eksiktir. |
| `quantity` | Satılan birim adedi. Temiz veride pozitif tam sayı; kirli dosyada eksik ve negatif örnekler bulunur. |
| `unit_price` | İndirim öncesi birim satış fiyatı (TL). |
| `discount_rate` | İndirim oranı, 0 ile 1 arasında; örneğin `0.10` yüzde 10 indirimdir. |
| `unit_cost` | Birim maliyet (TL). |
| `city` | Müşterinin şehri. |
| `payment_method` | Sentetik ödeme yöntemi. |

### `products.csv`

| Sütun | Açıklama |
|---|---|
| `product_id` | Benzersiz ürün kimliği; satış dosyasındaki referanslarla eşleşir. |
| `product_name` | Sentetik ürün adı ve model numarası. |
| `category` | Ürünün altı kategoriden biri. |
| `unit_cost` | Birim ürün maliyeti (TL). |
| `unit_price` | Liste birim satış fiyatı (TL); maliyetten yüksek olacak şekilde üretilir. |
| `stock_quantity` | Mevcut sentetik stok adedi; sıfır ve minimum altı örnekler içerir. |
| `minimum_stock` | Ürün için tanımlı minimum stok seviyesi. |

### `customers.csv`

| Sütun | Açıklama |
|---|---|
| `customer_id` | Benzersiz müşteri kimliği; temiz satış dosyasındaki referanslarla eşleşir. |
| `customer_name` | Sentetik ad ve soyad. |
| `segment` | Sentetik müşteri segmenti: Standart, Sadık veya Kurumsal. |
| `city` | Müşterinin yaşadığı şehir. |
| `join_date` | Müşterinin kayıt tarihi (`YYYY-MM-DD`). |

## Üretim kapsamı

120 ürün, 800 müşteri, altı kategori, 12 şehir ve Ocak–Kasım 2026 arasında farklı aylık yoğunluk ağırlıklarıyla 1.800 sipariş üretilir. Her sipariş 1–5 ürün kaleminden oluşur ve müşteriler siparişler arasında tekrar seçilebilir. Fiyatlar kategoriye göre değişen sentetik maliyet aralıkları ve pozitif marjlarla belirlenir.
