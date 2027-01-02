import csv
from datetime import date
from io import StringIO

import pandas as pd
import streamlit as st

from analytics.customer_analysis import CustomerAnalyzer
from analytics.business_insights import BusinessInsights
from analytics.product_analysis import ProductAnalyzer
from analytics.sales_analysis import SalesAnalyzer
from analytics.stock_analysis import StockAnalyzer
from models.data_manager import DataManager
from models.product import Product
from visualization.charts import (
    plotly_category_revenue,
    plotly_customer_segments,
    plotly_city_distribution,
    plotly_daily_sales,
    plotly_monthly_revenue,
    plotly_payment_distribution,
    plotly_product_ranking,
    plotly_top_customers,
)


st.set_page_config(
    page_title="RetailPulse | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --rp-navy: #14243a;
        --rp-blue: #2563eb;
        --rp-muted: #64748b;
        --rp-border: #e2e8f0;
        --rp-background: #f4f7fb;
    }
    .stApp { background: var(--rp-background); color: var(--rp-navy); }
    [data-testid="stSidebar"] { background: #14243a; }
    [data-testid="stSidebar"] * { color: #f8fafc; }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid var(--rp-border);
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 4px 14px rgba(20, 36, 58, 0.05);
    }
    [data-testid="stMetricLabel"] { color: var(--rp-muted); }
    h1, h2, h3 { color: var(--rp-navy); }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="RetailPulse verileri yükleniyor...")
def load_dashboard_data():
    """CSV verilerini önbelleğe alarak yükler; kaynak dosyalara yazmaz."""
    manager = DataManager()
    sales = manager.load_sales()
    products = manager.load_products()
    customers = manager.load_customers()
    manager.validate_columns(sales, products, customers)
    return sales, products, customers


def format_currency(value):
    return f"₺{value:,.2f}"


st.sidebar.markdown("# RetailPulse")
st.sidebar.caption("Business Intelligence")
st.sidebar.divider()
st.sidebar.markdown("### Navigasyon")
section = st.sidebar.radio(
    "Dashboard bölümü",
    ["Genel Bak\u0131\u015f", "Sat\u0131\u015f Analizi", "Product Analytics", "Inventory Management", "Customer Analytics", "Business Insights", "Report Center", "CSV Veri Y\u00fckleme", "Stok Takibi"],
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.markdown("### Filtreler")

st.title("RetailPulse")
st.caption("Satış ve stok performansınıza tek ekrandan bakın.")

try:
    default_sales, default_products, default_customers = load_dashboard_data()
    if "retailpulse_active_data" not in st.session_state:
        st.session_state["retailpulse_active_data"] = {
            "sales": default_sales.copy(),
            "products": default_products.copy(),
            "customers": default_customers.copy(),
        }
    active_data = st.session_state["retailpulse_active_data"]
    raw_sales = active_data["sales"].copy()
    raw_products = active_data["products"].copy()
    raw_customers = active_data["customers"].copy()
except FileNotFoundError as error:
    st.error(
        "Gerekli CSV dosyası bulunamadı. `data/sales.csv` ve "
        "`data/products.csv` dosyalarının proje klasöründe olduğunu kontrol edin."
    )
    st.caption(f"Sistem ayrıntısı: {error}")
    st.stop()
except (ValueError, pd.errors.ParserError, OSError) as error:
    st.error("Veri dosyaları okunamadı veya beklenen sütunları içermiyor.")
    st.caption(f"Sistem ayrıntısı: {error}")
    st.stop()
except Exception as error:
    st.error("Dashboard verileri yüklenirken beklenmeyen bir sorun oluştu.")
    st.caption(f"Sistem ayrıntısı: {error}")
    st.stop()

if raw_sales.empty:
    st.warning("Satış dosyasında gösterilecek kayıt bulunamadı.")
    st.stop()

sales = raw_sales.copy()
products = raw_products.copy()
sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
sales = sales.dropna(subset=["sale_date"])

if sales.empty:
    st.warning("Satış dosyasında geçerli bir satış tarihi bulunamadı.")
    st.stop()

min_date = sales["sale_date"].min().date()
max_date = sales["sale_date"].max().date()
chosen_dates = st.sidebar.date_input(
    "Tarih aralığı",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(chosen_dates, (tuple, list)):
    if len(chosen_dates) == 2:
        start_date, end_date = chosen_dates
    elif len(chosen_dates) == 1:
        start_date = end_date = chosen_dates[0]
    else:
        start_date, end_date = min_date, max_date
else:
    start_date = end_date = chosen_dates

category_options = sorted(products["category"].dropna().unique().tolist())
city_options = sorted(sales["city"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox(
    "Kategori", ["Tüm kategoriler", *category_options]
)
selected_city = st.sidebar.selectbox("Şehir", ["Tüm şehirler", *city_options])

filtered_sales = sales[
    sales["sale_date"].dt.date.between(start_date, end_date)
].copy()
filtered_products = products.copy()

if selected_category != "Tüm kategoriler":
    filtered_products = filtered_products[
        filtered_products["category"] == selected_category
    ]
    filtered_sales = filtered_sales[
        filtered_sales["product_id"].isin(filtered_products["product_id"])
    ]

if selected_city != "Tüm şehirler":
    filtered_sales = filtered_sales[filtered_sales["city"] == selected_city]

if filtered_sales.empty:
    st.info("Seçili tarih, kategori ve şehir filtrelerinde satış bulunamadı.")
    total_revenue = total_profit = order_count = average_order_value = 0
    analyzed_sales = filtered_sales
else:
    try:
        sales_analyzer = SalesAnalyzer(filtered_sales)
        sales_analyzer.calculate_revenue()
        sales_analyzer.calculate_discount()
        sales_analyzer.calculate_net_revenue()
        sales_analyzer.calculate_total_cost()
        sales_analyzer.calculate_profit()
        sales_analyzer.calculate_month()
        analyzed_sales = sales_analyzer.sales
    
      
    
        total_revenue = sales_analyzer.get_total_revenue()
        total_profit = sales_analyzer.get_total_profit()
        order_count = sales_analyzer.get_total_orders()
        average_order_value = sales_analyzer.get_average_order_value()
    except Exception as error:
        st.error("Seçili satış verileri analiz edilemedi.")
        st.caption(f"Sistem ayrıntısı: {error}")
        st.stop()

if section not in ("Inventory Management", "Customer Analytics", "Business Insights", "Report Center", "CSV Veri Y\u00fckleme"):
    kpi_columns = st.columns(4)
    if section == "Sat\u0131\u015f Analizi":
        monthly_growth_value = None
        if not analyzed_sales.empty:
            growth_values = sales_analyzer.get_monthly_growth().dropna()
            if not growth_values.empty:
                monthly_growth_value = float(growth_values.iloc[-1])
        growth_label = (
            f"{monthly_growth_value:+.1f}%"
            if monthly_growth_value is not None
            else "Yeterli d\u00f6nem yok"
        )
        kpi_columns[0].metric("Toplam gelir", format_currency(total_revenue))
        kpi_columns[1].metric("Toplam k\u00e2r", format_currency(total_profit))
        kpi_columns[2].metric("Toplam sipari\u015f", f"{order_count:,}")
        kpi_columns[3].metric("Ayl\u0131k b\u00fcy\u00fcme", growth_label)
    else:
        kpi_columns[0].metric("Toplam gelir", format_currency(total_revenue))
        kpi_columns[1].metric("Toplam k\u00e2r", format_currency(total_profit))
        kpi_columns[2].metric("Sipari\u015f say\u0131s\u0131", f"{order_count:,}")
        kpi_columns[3].metric(
            "Ortalama sipari\u015f tutar\u0131", format_currency(average_order_value)
        )
st.divider()

if section == "Genel Bak\u0131\u015f":
    st.subheader("Satış performansı")
    chart_columns = st.columns([1.5, 1])

    if analyzed_sales.empty:
        chart_columns[0].info("Aylık satış grafiği için veri yok.")
        chart_columns[1].info("Kategori grafiği için veri yok.")
    else:
        try:
            monthly_sales = sales_analyzer.get_monthly_sales()
            monthly_figure = plotly_monthly_revenue(monthly_sales)
            chart_columns[0].plotly_chart(monthly_figure, width="stretch")

            product_analyzer = ProductAnalyzer(
                analyzed_sales, filtered_products
            )
            category_revenue = product_analyzer.get_top_category_revenue()
            if category_revenue.empty:
                chart_columns[1].info("Kategori grafiği için veri yok.")
            else:
                category_figure = plotly_category_revenue(category_revenue)
                chart_columns[1].plotly_chart(category_figure, width="stretch")
        except Exception as error:
            st.error("Satış grafikleri oluşturulamadı.")
            st.caption(f"Sistem ayrıntısı: {error}")

    st.subheader("En çok satan ürünler")
    if analyzed_sales.empty:
        st.info("Seçili filtrelerde ürün satışı bulunamadı.")
    else:
        try:
            top_products = ProductAnalyzer(
                analyzed_sales, filtered_products
            ).get_top_selling_products()
            top_products_table = (
                top_products.rename("Satılan adet")
                .rename_axis("product_id")
                .reset_index()
                .merge(
                    filtered_products[["product_id", "product_name", "category"]],
                    on="product_id",
                    how="left",
                )
                .rename(
                    columns={
                        "product_name": "Ürün",
                        "category": "Kategori",
                        "Satılan adet": "Satılan adet",
                    }
                )
            )
            st.dataframe(
                top_products_table[["Ürün", "Kategori", "Satılan adet"]],
                hide_index=True,
                width="stretch",
            )
        except Exception as error:
            st.error("En çok satan ürünler tablosu hazırlanamadı.")
            st.caption(f"Sistem ayrıntısı: {error}")

if section == "Sat\u0131\u015f Analizi":
    st.subheader("Sales Analytics")
    st.caption(
        f"D\u00f6nem: {start_date:%d.%m.%Y} - {end_date:%d.%m.%Y} | "
        f"\u015eehir: {selected_city} | Kategori: {selected_category}"
    )

    if analyzed_sales.empty:
        st.info("Se\u00e7ili filtrelerde g\u00f6sterilecek sat\u0131\u015f verisi bulunamad\u0131.")
    else:
        chart_columns = st.columns(2)
        try:
            daily_sales = sales_analyzer.get_daily_sales()
            daily_figure = plotly_daily_sales(daily_sales)
            chart_columns[0].plotly_chart(daily_figure, width="stretch")

            monthly_sales = sales_analyzer.get_monthly_sales()
            monthly_figure = plotly_monthly_revenue(monthly_sales)
            chart_columns[1].plotly_chart(monthly_figure, width="stretch")
        except Exception as error:
            st.error("G\u00fcnl\u00fck veya ayl\u0131k sat\u0131\u015f grafi\u011fi olu\u015fturulamad\u0131.")
            st.caption(f"Sistem ayr\u0131nt\u0131s\u0131: {error}")

        distribution_columns = st.columns(2)
        try:
            city_sales = sales_analyzer.get_city_sales()
            distribution_columns[0].markdown("#### \u015eehirlere g\u00f6re sat\u0131\u015f")
            if city_sales.empty:
                distribution_columns[0].info("\u015eehir sat\u0131\u015f verisi bulunamad\u0131.")
            else:
                city_figure = plotly_city_distribution(
                    city_sales, "Net Revenue (TL)", "Sales by City"
                )
                distribution_columns[0].plotly_chart(city_figure, width="stretch")

            payment_distribution = sales_analyzer.get_payment_distribution()
            distribution_columns[1].markdown("#### \u00d6deme y\u00f6ntemlerine g\u00f6re da\u011f\u0131l\u0131m")
            if payment_distribution.empty:
                distribution_columns[1].info("\u00d6deme y\u00f6ntemi verisi bulunamad\u0131.")
            else:
                payment_figure = plotly_payment_distribution(payment_distribution)
                distribution_columns[1].plotly_chart(payment_figure, width="stretch")
        except Exception as error:
            st.error("Sat\u0131\u015f da\u011f\u0131l\u0131mlar\u0131 g\u00f6sterilemedi.")
            st.caption(f"Sistem ayr\u0131nt\u0131s\u0131: {error}")

        st.subheader("Detayl\u0131 sat\u0131\u015f kay\u0131tlar\u0131")
        detail_columns = [
            "sale_date", "order_id", "product_id", "city", "payment_method",
            "quantity", "gross_revenue", "discount_amount", "net_revenue", "profit",
        ]
        detail_table = analyzed_sales[detail_columns].rename(
            columns={
                "sale_date": "Tarih",
                "order_id": "Sipari\u015f",
                "product_id": "\u00dcr\u00fcn kodu",
                "city": "\u015eehir",
                "payment_method": "\u00d6deme y\u00f6ntemi",
                "quantity": "Adet",
                "gross_revenue": "Br\u00fct sat\u0131\u015f (TL)",
                "discount_amount": "\u0130ndirim (TL)",
                "net_revenue": "Net sat\u0131\u015f (TL)",
                "profit": "K\u00e2r (TL)",
            }
        )
        st.dataframe(detail_table, hide_index=True, width="stretch")

if section == "Product Analytics":
    st.subheader("Product Analytics")
    st.caption("Se\u00e7ili tarih, \u015fehir ve kategori filtrelerine g\u00f6re \u00fcr\u00fcn performans\u0131")

    product_search = st.sidebar.text_input("\u00dcr\u00fcn ara", placeholder="\u00dcr\u00fcn ad\u0131 veya kodu")
    product_sort_metric = st.sidebar.selectbox(
        "Tablo s\u0131ralama \u00f6l\u00e7\u00fct\u00fc",
        ["Sat\u0131\u015f adedi", "Net gelir", "K\u00e2r", "K\u00e2r marj\u0131"],
    )
    product_sort = st.sidebar.selectbox(
        "S\u0131ralama y\u00f6n\u00fc",
        ["Azalan", "Artan"],
    )

    if analyzed_sales.empty:
        st.info("Se\u00e7ili filtrelerde \u00fcr\u00fcn sat\u0131\u015f\u0131 bulunamad\u0131.")
    else:
        try:
            product_analyzer = ProductAnalyzer(analyzed_sales, filtered_products)
            rankings = {
                "En \u00e7ok satan": ("Sat\u0131lan adet", product_analyzer.get_top_selling_products()),
                "En fazla gelir": ("Gelir (TL)", product_analyzer.get_top_revenue_products()),
                "En fazla k\u00e2r": ("K\u00e2r (TL)", product_analyzer.get_top_profit_products()),
                "Zarar edenler": ("Zarar (TL)", product_analyzer.get_loss_products()),
            }
            ranking_tabs = st.tabs(list(rankings))
            product_lookup = filtered_products[["product_id", "product_name", "category"]]

            for tab, (ranking_name, ranking_data) in zip(ranking_tabs, rankings.items()):
                value_label, values = ranking_data
                with tab:
                    if values.empty:
                        st.info("Bu filtrelerde g\u00f6sterilecek \u00fcr\u00fcn yok.")
                        continue

                    ranking_figure = plotly_product_ranking(
                        values, value_label, ranking_name
                    )
                    st.plotly_chart(ranking_figure, width="stretch")

                    table = (
                        values.rename(value_label)
                        .rename_axis("product_id")
                        .reset_index()
                        .merge(product_lookup, on="product_id", how="left")
                        .rename(
                            columns={
                                "product_id": "\u00dcr\u00fcn kodu",
                                "product_name": "\u00dcr\u00fcn",
                                "category": "Kategori",
                            }
                        )
                    )
                    if product_search:
                        query = product_search.strip().casefold()
                        table = table[
                            table["\u00dcr\u00fcn"].str.casefold().str.contains(query, na=False)
                            | table["\u00dcr\u00fcn kodu"].str.casefold().str.contains(query, na=False)
                        ]
                    table = table.sort_values(
                        value_label,
                        ascending=product_sort == "Artan",
                    )
                    if table.empty:
                        st.info("Arama metniyle e\u015fle\u015fen \u00fcr\u00fcn bulunamad\u0131.")
                    else:
                        st.dataframe(
                            table[["\u00dcr\u00fcn kodu", "\u00dcr\u00fcn", "Kategori", value_label]],
                            hide_index=True,
                            width="stretch",
                        )

            st.subheader("T\u00fcm \u00fcr\u00fcn performans\u0131")
            performance_table = product_analyzer.get_product_performance()
            if product_search:
                query = product_search.strip().casefold()
                performance_table = performance_table[
                    performance_table["product_name"].str.casefold().str.contains(query, na=False)
                    | performance_table["product_id"].str.casefold().str.contains(query, na=False)
                ]

            sort_columns = {
                "Sat\u0131\u015f adedi": "quantity_sold",
                "Net gelir": "net_revenue",
                "K\u00e2r": "profit",
                "K\u00e2r marj\u0131": "profit_margin",
            }
            performance_table = performance_table.sort_values(
                sort_columns[product_sort_metric],
                ascending=product_sort == "Artan",
            )
            performance_table = performance_table.rename(
                columns={
                    "product_id": "\u00dcr\u00fcn kodu",
                    "product_name": "\u00dcr\u00fcn",
                    "category": "Kategori",
                    "quantity_sold": "Sat\u0131\u015f adedi",
                    "net_revenue": "Net gelir",
                    "profit": "K\u00e2r",
                    "profit_margin": "K\u00e2r marj\u0131 (%)",
                }
            )
            if performance_table.empty:
                st.info("Arama metniyle e\u015fle\u015fen \u00fcr\u00fcn bulunamad\u0131.")
            else:
                st.dataframe(
                    performance_table[
                        [
                            "\u00dcr\u00fcn kodu",
                            "\u00dcr\u00fcn",
                            "Kategori",
                            "Sat\u0131\u015f adedi",
                            "Net gelir",
                            "K\u00e2r",
                            "K\u00e2r marj\u0131 (%)",
                        ]
                    ],
                    hide_index=True,
                    width="stretch",
                    column_config={
                        "Sat\u0131\u015f adedi": st.column_config.NumberColumn(format="%d"),
                        "Net gelir": st.column_config.NumberColumn(format="\u20ba%.2f"),
                        "K\u00e2r": st.column_config.NumberColumn(format="\u20ba%.2f"),
                        "K\u00e2r marj\u0131 (%)": st.column_config.NumberColumn(format="%.2f%%"),
                    },
                )
        except Exception as error:
            st.error("\u00dcr\u00fcn analizleri haz\u0131rlanamad\u0131.")
            st.caption(f"Sistem ayr\u0131nt\u0131s\u0131: {error}")

if section == "Customer Analytics":
    st.subheader("Customer Analytics")
    st.caption("Se\u00e7ili tarih, kategori ve \u015fehir filtrelerine g\u00f6re m\u00fc\u015fteri performans\u0131")
    try:
        customer_analyzer = CustomerAnalyzer(raw_customers.copy())
        customer_count = customer_analyzer.get_total_customers()
        active_customer_count = customer_analyzer.get_purchasing_customer_count(analyzed_sales)
        repeat_customer_rate = customer_analyzer.get_repeat_customer_rate(analyzed_sales)
        average_customer_spending = customer_analyzer.get_average_spending_per_customer(analyzed_sales)

        customer_kpis = st.columns(4)
        customer_kpis[0].metric("Toplam m\u00fc\u015fteri", f"{customer_count:,}")
        customer_kpis[1].metric("Aktif m\u00fc\u015fteri", f"{active_customer_count:,}")
        customer_kpis[2].metric("Tekrar al\u0131\u015fveri\u015f oran\u0131", f"{repeat_customer_rate:.1f}%")
        customer_kpis[3].metric("M\u00fc\u015fteri ba\u015f\u0131na ortalama harcama", format_currency(average_customer_spending))

        visual_columns = st.columns(2)
        if analyzed_sales.empty:
            visual_columns[0].info("M\u00fc\u015fteri segmentlerini g\u00f6sterecek sat\u0131\u015f verisi yok.")
            visual_columns[1].info("\u015eehir da\u011f\u0131l\u0131m\u0131 i\u00e7in sat\u0131\u015f verisi yok.")
        else:
            customer_segments = customer_analyzer.get_customer_segments(analyzed_sales)
            segment_figure = plotly_customer_segments(customer_segments)
            visual_columns[0].plotly_chart(segment_figure, width="stretch")

            customers_by_city = customer_analyzer.get_customer_distribution_by_city(analyzed_sales)
            visual_columns[1].markdown("#### \u015eehirlere g\u00f6re m\u00fc\u015fteri da\u011f\u0131l\u0131m\u0131")
            if customers_by_city.empty:
                visual_columns[1].info("\u015eehir da\u011f\u0131l\u0131m verisi bulunamad\u0131.")
            else:
                city_figure = plotly_city_distribution(
                    customers_by_city, "Customers", "Customers by City"
                )
                visual_columns[1].plotly_chart(city_figure, width="stretch")

        st.subheader("En fazla harcama yapan m\u00fc\u015fteriler")
        if analyzed_sales.empty:
            st.info("Se\u00e7ili filtrelerde m\u00fc\u015fteri harcamas\u0131 bulunamad\u0131.")
        else:
            top_customers = customer_analyzer.get_top_valuable_customers(analyzed_sales)
            top_customer_table = (
                top_customers.rename("total_spending")
                .rename_axis("customer_id")
                .reset_index()
                .merge(
                    raw_customers[["customer_id", "customer_name", "city"]],
                    on="customer_id",
                    how="left",
                )
            )
            top_columns = st.columns([1.2, 1])
            top_customer_figure = plotly_top_customers(
                top_customer_table.set_index("customer_name")["total_spending"]
            )
            top_columns[0].plotly_chart(top_customer_figure, width="stretch")
            top_columns[1].dataframe(
                top_customer_table.rename(
                    columns={
                        "customer_name": "M\u00fc\u015fteri",
                        "customer_id": "M\u00fc\u015fteri kodu",
                        "city": "\u015eehir",
                        "total_spending": "Toplam harcama (TL)",
                    }
                )[["M\u00fc\u015fteri kodu", "M\u00fc\u015fteri", "\u015eehir", "Toplam harcama (TL)"]],
                hide_index=True,
                width="stretch",
            )

        st.subheader("M\u00fc\u015fteri detaylar\u0131")
        customer_details = customer_analyzer.get_customer_performance(analyzed_sales)
        if selected_city != "T\u00fcm \u015fehirler":
            customer_details = customer_details[customer_details["city"] == selected_city]
        customer_details = customer_details.rename(
            columns={
                "customer_id": "M\u00fc\u015fteri kodu",
                "customer_name": "M\u00fc\u015fteri",
                "segment": "Segment",
                "city": "\u015eehir",
                "join_date": "Kay\u0131t tarihi",
                "total_spending": "Toplam harcama (TL)",
                "order_count": "Sipari\u015f say\u0131s\u0131",
                "active": "Aktif",
                "repeat_customer": "Tekrar m\u00fc\u015fterisi",
            }
        )
        st.dataframe(customer_details, hide_index=True, width="stretch")
    except Exception as error:
        st.error("M\u00fc\u015fteri analizleri haz\u0131rlanamad\u0131.")
        st.caption(f"Sistem ayr\u0131nt\u0131s\u0131: {error}")

if section == "Business Insights":
    st.subheader("Business Insights")
    st.caption(
        "Bu sayfadaki \u00f6neriler mevcut analiz \u00e7\u0131kt\u0131lar\u0131 \u00fczerinde tan\u0131ml\u0131 i\u015f kurallar\u0131ndan \u00fcretilir."
    )

    if analyzed_sales.empty:
        st.info("\u00d6neri \u00fcretmek i\u00e7in se\u00e7ili filtrelerde sat\u0131\u015f verisi bulunamad\u0131.")
    elif filtered_products.empty:
        st.info("\u00d6neri \u00fcretmek i\u00e7in se\u00e7ili kategoride \u00fcr\u00fcn bulunamad\u0131.")
    else:
        try:
            insight_stock_analyzer = StockAnalyzer(
                filtered_products.copy(), analyzed_sales.copy()
            )
            insight_product_analyzer = ProductAnalyzer(
                analyzed_sales, filtered_products.copy()
            )
            recommendation_engine = BusinessInsights(
                insight_stock_analyzer,
                insight_product_analyzer,
                sales_analyzer,
            )
            recommendations = recommendation_engine.generate_recommendations()

            priorities = sorted({item.get("priority", "Belirtilmedi") for item in recommendations})
            recommendation_categories = sorted(
                {item.get("category", "Belirtilmedi") for item in recommendations}
            )
            selected_priorities = st.sidebar.multiselect(
                "\u00d6neri \u00f6nceli\u011fi",
                priorities,
                default=priorities,
                key="business_insights_priorities",
            )
            selected_recommendation_categories = st.sidebar.multiselect(
                "\u00d6neri kategorisi",
                recommendation_categories,
                default=recommendation_categories,
                key="business_insights_categories",
            )
            visible_recommendations = [
                item
                for item in recommendations
                if item.get("priority", "Belirtilmedi") in selected_priorities
                and item.get("category", "Belirtilmedi")
                in selected_recommendation_categories
            ]

            st.caption(f"G\u00f6sterilen \u00f6neri: {len(visible_recommendations)} / {len(recommendations)}")
            if not visible_recommendations:
                st.success("Se\u00e7ili filtrelerde g\u00f6sterilecek \u00f6neri bulunmuyor.")
            else:
                for recommendation in visible_recommendations:
                    title = recommendation.get("title", "\u00d6neri")
                    description = recommendation.get("description", "A\u00e7\u0131klama belirtilmemi\u015f.")
                    related_product = recommendation.get("related_product")
                    if related_product:
                        related_context = f"\u00dcr\u00fcn: {related_product}"
                    elif " kategorisinin k\u00e2r marj\u0131" in description:
                        category_name = description.split(" kategorisinin", 1)[0]
                        related_context = f"\u0130lgili kategori: {category_name}"
                    elif title == "Sat\u0131\u015f performans\u0131 d\u00fc\u015ft\u00fc":
                        related_context = "\u0130lgili kapsam: Genel sat\u0131\u015f"
                    else:
                        related_context = "\u0130lgili \u00fcr\u00fcn/kategori: Belirtilmemi\u015f"

                    with st.container(border=True):
                        card_header = st.columns([3, 1, 1])
                        card_header[0].markdown(f"#### {title}")
                        card_header[1].caption(
                            f"\u00d6ncelik: {recommendation.get('priority', 'Belirtilmedi')}"
                        )
                        card_header[2].caption(
                            f"Kategori: {recommendation.get('category', 'Belirtilmedi')}"
                        )
                        st.write(f"**Neden \u00fcretildi:** {description}")
                        st.write(f"**\u0130lgili kay\u0131t:** {related_context}")
                        st.info(
                            f"**\u00d6nerilen i\u015flem:** {recommendation.get('action', '\u0130\u015flem belirtilmemi\u015f.')}"
                        )
        except Exception as error:
            st.error("Business Insights \u00f6nerileri olu\u015fturulamad\u0131.")
            st.caption(f"Sistem ayr\u0131nt\u0131s\u0131: {error}")

if section == "Report Center":
    st.subheader("Report Center")
    st.caption(
        f"Raporlar se\u00e7ili filtreleri kullan\u0131r: {start_date:%d.%m.%Y} - "
        f"{end_date:%d.%m.%Y}, {selected_city}, {selected_category}."
    )

    report_names = {
        "Sat\u0131\u015f raporu": "sales",
        "\u00dcr\u00fcn performans\u0131 raporu": "products",
        "Stok raporu": "inventory",
        "M\u00fc\u015fteri raporu": "customers",
        "\u0130\u015fletme \u00f6nerileri raporu": "business",
    }
    selected_report = st.selectbox("\u0130ndirilecek rapor", list(report_names))
    report_type = report_names[selected_report]
    report_data = pd.DataFrame()

    try:
        if report_type == "sales":
            report_data = analyzed_sales.copy()
        elif report_type == "products":
            report_data = ProductAnalyzer(
                analyzed_sales, filtered_products
            ).get_product_performance()
        elif report_type == "inventory":
            report_stock_analyzer = StockAnalyzer(
                filtered_products.copy(), analyzed_sales.copy()
            )
            report_data = report_stock_analyzer.get_stock_status()
            try:
                report_data = report_stock_analyzer.get_stock_depletion_estimate()
            except (KeyError, ValueError, TypeError):
                report_data["daily_average_sales"] = 0
                report_data["estimated_stock_days"] = pd.NA
        elif report_type == "customers":
            report_data = CustomerAnalyzer(raw_customers.copy()).get_customer_performance(
                analyzed_sales
            )
            if selected_city != "T\u00fcm \u015fehirler":
                report_data = report_data[report_data["city"] == selected_city]
        else:
            if analyzed_sales.empty or filtered_products.empty:
                report_data = pd.DataFrame(
                    columns=["title", "description", "priority", "category", "related_product", "action"]
                )
            else:
                report_stock_analyzer = StockAnalyzer(
                    filtered_products.copy(), analyzed_sales.copy()
                )
                report_product_analyzer = ProductAnalyzer(
                    analyzed_sales, filtered_products.copy()
                )
                report_insights = BusinessInsights(
                    report_stock_analyzer, report_product_analyzer, sales_analyzer
                ).generate_recommendations()
                report_data = pd.DataFrame(report_insights)

        st.markdown("#### Rapor ön izlemesi")
        st.dataframe(report_data, hide_index=True, width="stretch")
        csv_data = report_data.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="CSV raporunu indir",
            data=csv_data,
            file_name=f"retailpulse_{report_type}_report.csv",
            mime="text/csv",
            disabled=report_data.empty,
        )
        st.caption(
            "`st.download_button`, ön izlenen veriyi indirme düğmesine bağlar. "
            "Burada DataFrame önce CSV metnine çevrilip UTF-8 kodlanır; düğmeye "
            "basıldığında tarayıcı dosyayı belirtilen ad ve MIME türüyle indirir."
        )
    except Exception as error:
        st.error("Rapor hazırlanamadı.")
        st.caption(f"Sistem ayrıntısı: {error}")

if section == "CSV Veri Y\u00fckleme":
    st.subheader("CSV veri y\u00fckleme")
    st.write(
        "Sat\u0131\u015f, \u00fcr\u00fcn ve m\u00fc\u015fteri CSV dosyalar\u0131n\u0131 ayr\u0131 ayr\u0131 se\u00e7. Dosyalar \u00f6nce do\u011frulan\u0131p "
        "\u00f6nizlenir; onaylad\u0131\u011f\u0131nda bu oturumdaki t\u00fcm dashboard sayfalar\u0131 yeni verileri kullan\u0131r."
    )
    if st.session_state.get("retailpulse_data_source") == "uploaded":
        st.caption("Dashboard onaylanm\u0131\u015f oturum verisini kullan\u0131yor.")

    upload_manager = DataManager()
    upload_specs = {
        "sales": ("Sat\u0131\u015f CSV", "sales_upload", "sales.csv"),
        "products": ("\u00dcr\u00fcn CSV", "products_upload", "products.csv"),
        "customers": ("M\u00fc\u015fteri CSV", "customers_upload", "customers.csv"),
    }
    current_data = {
        "sales": raw_sales.copy(),
        "products": raw_products.copy(),
        "customers": raw_customers.copy(),
    }
    candidate_data = {name: frame.copy() for name, frame in current_data.items()}
    uploaded_frames = {}
    upload_errors = {}

    for data_name, (label, widget_key, help_text) in upload_specs.items():
        uploaded_file = st.file_uploader(
            label,
            type=["csv"],
            key=widget_key,
            help=f"CSV bi\u00e7iminde {help_text} dosyas\u0131 se\u00e7.",
        )
        if uploaded_file is None:
            continue
        try:
            file_bytes = uploaded_file.getvalue()
            try:
                csv_text = file_bytes.decode("utf-8-sig")
            except UnicodeDecodeError:
                csv_text = file_bytes.decode("cp1254")

            sample = csv_text[:65536]
            try:
                delimiter = csv.Sniffer().sniff(sample, delimiters=",;").delimiter
            except csv.Error:
                header = next((line for line in sample.splitlines() if line.strip()), "")
                delimiter = ";" if header.count(";") > header.count(",") else ","

            frame = pd.read_csv(StringIO(csv_text), sep=delimiter)
            frame.columns = frame.columns.astype(str).str.strip().str.lstrip("\ufeff")
            uploaded_frames[data_name] = frame
            candidate_data[data_name] = frame
            if frame.empty:
                upload_errors[data_name] = "CSV dosyasında veri satırı bulunamadı."
        except (UnicodeDecodeError, pd.errors.ParserError, ValueError, OSError) as error:
            upload_errors[data_name] = f"Dosya okunamad\u0131: {error}"

    schema_errors = {}
    for data_name, frame in uploaded_frames.items():
        test_data = {name: value.copy() for name, value in current_data.items()}
        test_data[data_name] = frame
        try:
            upload_manager.validate_columns(
                test_data["sales"], test_data["products"], test_data["customers"]
            )
        except ValueError as error:
            schema_errors[data_name] = str(error)

    try:
        upload_manager.validate_columns(
            candidate_data["sales"],
            candidate_data["products"],
            candidate_data["customers"],
        )
        complete_schema_valid = True
    except ValueError as error:
        complete_schema_valid = False
        st.error(f"Dosya s\u00fctunlar\u0131 do\u011frulanamad\u0131: {error}")

    missing_by_dataset = upload_manager.check_missing_values(
        candidate_data["sales"],
        candidate_data["products"],
        candidate_data["customers"],
    )
    invalid_records_by_dataset = {"sales": pd.DataFrame(), "products": pd.DataFrame(), "customers": pd.DataFrame()}
    record_validation_error = None
    if complete_schema_valid:
        try:
            invalid_records_by_dataset = upload_manager.validate_records(
                candidate_data["sales"],
                candidate_data["products"],
                candidate_data["customers"],
            )
        except (KeyError, TypeError, ValueError) as error:
            record_validation_error = str(error)

    incomplete_rows = 0
    if uploaded_frames:
        st.subheader("Y\u00fcklenen dosyalar\u0131n kontrol\u00fc")
        for data_name, frame in uploaded_frames.items():
            label = upload_specs[data_name][0]
            st.markdown(f"#### {label}")
            st.dataframe(frame.head(10), hide_index=True, width="stretch")

            missing_by_column = missing_by_dataset[data_name]
            invalid_indexes = set(invalid_records_by_dataset[data_name].index)
            invalid_mask = frame.isna().any(axis=1) | frame.index.isin(invalid_indexes)
            invalid_count = int(invalid_mask.sum())
            valid_count = int(len(frame) - invalid_count)
            if record_validation_error is None:
                incomplete_rows += invalid_count
            count_columns = st.columns(3)
            count_columns[0].metric("Toplam kay\u0131t", f"{len(frame):,}")
            count_columns[1].metric(
                "Ge\u00e7erli kay\u0131t", f"{valid_count:,}" if record_validation_error is None else "—"
            )
            count_columns[2].metric(
                "Hatal\u0131 kay\u0131t", f"{invalid_count:,}" if record_validation_error is None else "—"
            )

            if data_name in upload_errors:
                st.error(upload_errors[data_name])
            elif data_name in schema_errors:
                st.error(f"Gerekli s\u00fctunlar eksik veya uyumsuz: {schema_errors[data_name]}")
            elif record_validation_error:
                st.error(
                    "Kay\u0131t do\u011frulamas\u0131 tamamlanamad\u0131. "
                    f"Sistem ayr\u0131nt\u0131s\u0131: {record_validation_error}"
                )
            elif invalid_count:
                st.warning(
                    "Eksik alan veya mevcut DataManager kurallar\u0131na g\u00f6re ge\u00e7ersiz kay\u0131tlar var. "
                    "Dosyay\u0131 kendi temizleme ak\u0131\u015f\u0131nda "
                    "d\u00fczeltip yeniden y\u00fcklemeden dashboard'a uygulayamazs\u0131n."
                )
            else:
                st.success(
                    "CSV okunabildi; gerekli s\u00fctunlar mevcut ve mevcut kay\u0131t kontrolleri ge\u00e7ti."
                )

            missing_summary = missing_by_column[missing_by_column > 0]
            if not missing_summary.empty:
                with st.expander("Eksik de\u011fer d\u00f6k\u00fcm\u00fc"):
                    st.dataframe(
                        missing_summary.rename("Eksik de\u011fer say\u0131s\u0131").rename_axis("S\u00fctun").reset_index(),
                        hide_index=True,
                        width="stretch",
                    )

    if upload_errors:
        for data_name, message in upload_errors.items():
            st.error(f"{upload_specs[data_name][0]}: {message}")

    can_apply = (
        bool(uploaded_frames)
        and not upload_errors
        and not schema_errors
        and complete_schema_valid
        and record_validation_error is None
        and incomplete_rows == 0
    )
    if not uploaded_frames and not upload_errors:
        st.info("Uygulamak i\u00e7in yukar\u0131dan en az bir CSV dosyas\u0131 se\u00e7.")

    if st.button(
        "Onayla ve dashboard'da kullan",
        type="primary",
        disabled=not can_apply,
        key="apply_uploaded_data",
    ):
        st.session_state["retailpulse_active_data"] = {
            name: frame.copy() for name, frame in candidate_data.items()
        }
        st.session_state["retailpulse_data_source"] = "uploaded"
        st.rerun()

    st.caption(
        "Kay\u0131t say\u0131m\u0131, eksik alanlar\u0131 ve mevcut DataManager.validate_records() "
        "kurallar\u0131n\u0131 i\u015faretler; burada kay\u0131t silinmez veya de\u011fi\u015ftirilmez. "
        "DataManager taraf\u0131nda tan\u0131ml\u0131 olmayan kurallar bu ekranda do\u011frulanmaz. "
        "Mevcut DataManager.clean_sales_data() sabit data/sales_dirty.csv "
        "dosyas\u0131n\u0131 okuyup data/sales_clean.csv yazd\u0131 i\u00e7in y\u00fcklenen dosyalara \u00e7a\u011fr\u0131lmaz."
    )

if section == "Inventory Management":
    st.subheader("Inventory Management")
    if raw_products.empty:
        st.info("Stok verisi y\u00fcklenmedi veya \u00fcr\u00fcn katalo\u011fu bo\u015f.")
    elif filtered_products.empty:
        st.info("Se\u00e7ili kategori i\u00e7in stokta \u00fcr\u00fcn bulunamad\u0131.")
    else:
        try:
            inventory_analyzer = StockAnalyzer(filtered_products.copy(), sales.copy())
            inventory_data = inventory_analyzer.get_stock_status()
            velocity_available = False
            try:
                inventory_data = inventory_analyzer.get_stock_depletion_estimate()
                velocity_available = bool(inventory_data["daily_average_sales"].gt(0).any())
            except (KeyError, ValueError, TypeError) as error:
                st.info("Tahmini stok t\u00fckenme s\u00fcresi hesaplanamad\u0131. Sat\u0131\u015f verisi alanlar\u0131n\u0131 kontrol edin.")
                st.caption(f"Ayr\u0131nt\u0131: {error}")
                inventory_data["estimated_stock_days"] = pd.NA

            product_options = {
                f"{row.product_name} ({row.product_id})": row.product_id
                for row in inventory_data.itertuples()
            }
            selected_product_label = st.sidebar.selectbox(
                "\u00dcr\u00fcn", ["T\u00fcm \u00fcr\u00fcnler", *product_options.keys()]
            )
            if selected_product_label == "T\u00fcm \u00fcr\u00fcnler":
                visible_inventory = inventory_data.copy()
            else:
                visible_inventory = inventory_data[
                    inventory_data["product_id"] == product_options[selected_product_label]
                ].copy()

            if not velocity_available:
                st.info("Sat\u0131\u015f h\u0131z\u0131 hesaplanamad\u0131: son 30 g\u00fcnde \u00fcr\u00fcn bazl\u0131 sat\u0131\u015f bulunamad\u0131. Tahmini s\u00fcre 'Hesaplanamad\u0131' olarak g\u00f6sterilir.")

            selected_products = visible_inventory[[
                "product_id", "product_name", "category", "unit_cost", "unit_price",
                "stock_quantity", "minimum_stock"
            ]].copy()
            selected_stock_analyzer = StockAnalyzer(selected_products, sales.copy())
            inventory_value = selected_stock_analyzer.get_total_inventory_value()
            stocked_count = int(visible_inventory["stock_quantity"].gt(0).sum())
            critical_count = int((visible_inventory["stock_status"] == "Critical").sum())
            out_count = int((visible_inventory["stock_status"] == "Out of Stock").sum())

            inventory_kpis = st.columns(4)
            inventory_kpis[0].metric("Toplam stok de\u011feri", format_currency(inventory_value))
            inventory_kpis[1].metric("Stokta bulunan \u00fcr\u00fcn", f"{stocked_count:,}")
            inventory_kpis[2].metric("Kritik stok", f"{critical_count:,}")
            inventory_kpis[3].metric("T\u00fckenen \u00fcr\u00fcn", f"{out_count:,}")

            if critical_count:
                st.warning(f"Kritik stok: {critical_count} \u00fcr\u00fcn minimum seviyede veya alt\u0131nda.")
            if out_count:
                st.error(f"Stoku t\u00fckenen \u00fcr\u00fcn: {out_count}.")
            if not critical_count and not out_count:
                st.success("Se\u00e7ili \u00fcr\u00fcnlerde kritik veya t\u00fckenmi\u015f stok yok.")

            model_rows=[]
            for row in visible_inventory.itertuples(index=False):
                product=Product(row.product_id,row.product_name,row.category,row.unit_cost,row.unit_price,int(row.stock_quantity),int(row.minimum_stock))
                info=product.get_product_info()
                if product.is_out_of_stock():
                    status="T\u00fckendi"
                elif product.is_low_stock():
                    status="Kritik stok"
                else:
                    status="Stokta"
                days=getattr(row,"estimated_stock_days",pd.NA)
                days_label="Hesaplanamad\u0131" if pd.isna(days) else f"{float(days):.1f} g\u00fcn"
                model_rows.append({
                    "product_id":info["product_id"],"product_name":info["product_name"],"category":info["category"],
                    "stock_quantity":info["stock_quantity"],"minimum_stock":info["minimum_stock"],
                    "stock_status":status,"estimated_stock_days":days_label,
                })
            inventory_table=pd.DataFrame(model_rows).rename(columns={
                "product_id":"\u00dcr\u00fcn kodu","product_name":"\u00dcr\u00fcn","category":"Kategori",
                "stock_quantity":"Mevcut stok","minimum_stock":"Minimum stok","stock_status":"Stok durumu",
                "estimated_stock_days":"Tahmini t\u00fckenme s\u00fcresi",
            })
            st.dataframe(inventory_table,hide_index=True,width="stretch")
        except Exception as error:
            st.error("Stok y\u00f6netimi verileri haz\u0131rlanamad\u0131.")
            st.caption(f"Sistem ayr\u0131nt\u0131s\u0131: {error}")

if section in ("Genel Bakış", "Stok Takibi"):
    st.subheader("Kritik stok uyarıları")
    try:
        stock_analyzer = StockAnalyzer(filtered_products.copy(), sales.copy())
        stock_data = stock_analyzer.get_stock_status()
        critical_stock = stock_analyzer.get_critical_stock_products()
        if critical_stock.empty:
            st.success("Seçili kategoride kritik seviyede ürün yok.")
        else:
            st.warning(
                f"{len(critical_stock)} ürün minimum stok seviyesinde veya altında."
            )
            stock_table = critical_stock[
                ["product_name", "category", "stock_quantity", "minimum_stock"]
            ].rename(
                columns={
                    "product_name": "Ürün",
                    "category": "Kategori",
                    "stock_quantity": "Mevcut stok",
                    "minimum_stock": "Minimum stok",
                }
            )
            st.dataframe(stock_table, hide_index=True, width="stretch")
    except Exception as error:
        st.error("Stok durumu yüklenemedi.")
        st.caption(f"Sistem ayrıntısı: {error}")

st.caption(
    "Gelir, kâr ve sipariş metrikleri seçili tarih, kategori ve şehir filtrelerine göre hesaplanır. "
    "Stok uyarıları seçili kategoriye göre gösterilir."
)
