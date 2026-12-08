import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

# Sayfa Ayarları
st.set_page_config(page_title="Müşteri Kayıp (Churn) Analizi", layout="wide")
st.title("📊 Telco Müşteri Kayıp (Churn) Tahmin Paneli")
st.markdown("PostgreSQL veritabanı ve Random Forest modeli ile entegre canlı analiz ekranı.")

# PostgreSQL Bağlantısı
DB_USER = "postgres"
DB_PASS = "123456"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "churn_db"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# Veritabanından JOIN ile Birleştirilmiş Veriyi Çekme
@st.cache_data
def load_data():
    query = """
    SELECT 
        c.customer_id,
        c.gender,
        c.tenure,
        c.internet_service,
        c.contract,
        c.payment_method,
        c.monthly_charges,
        c.churn AS gercek_durum,
        p.predicted_churn AS tahmin,
        p.churn_probability AS kayip_olasiligi
    FROM customers c
    JOIN churn_predictions p ON c.customer_id = p.customer_id
    ORDER BY p.churn_probability DESC;
    """
    return pd.read_sql(query, engine)

df = load_data()

# Üst Özet Kartları (KPI)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Test Müşteri Sayısı", len(df))
col2.metric("Yüksek Riskli Müşteri (>%70)", len(df[df["kayip_olasiligi"] > 0.70]))
col3.metric("Ortalama Aylık Fatura", f"${df['monthly_charges'].mean():.2f}")
col4.metric("Tahmin Edilen Kayıp Oranı", f"%{(df['tahmin'].mean() * 100):.1f}")

st.divider()

# Sol Filtre Menüsü
st.sidebar.header("Filtreleme Seçenekleri")
selected_contract = st.sidebar.multiselect(
    "Sözleşme Türü Seçin:",
    options=df["contract"].unique(),
    default=df["contract"].unique()
)

min_prob = st.sidebar.slider("Minimum Kayıp Olasılığı:", 0.0, 1.0, 0.5, 0.05)

filtered_df = df[
    (df["contract"].isin(selected_contract)) & 
    (df["kayip_olasiligi"] >= min_prob)
]

# Grafik ve Tablo Alanı
left_col, right_col = st.columns([1, 2])

with left_col:
    st.subheader("Sözleşme Türüne Göre Ortalama Risk")
    chart_data = df.groupby("contract")["kayip_olasiligi"].mean()
    st.bar_chart(chart_data)

with right_col:
    st.subheader(f"Riskli Müşteri Listesi ({len(filtered_df)} Kayıt)")
    st.dataframe(filtered_df, use_container_width=True, height=400)