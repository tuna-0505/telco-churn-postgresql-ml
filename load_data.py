import pandas as pd
from sqlalchemy import create_engine

# 1. PostgreSQL Bağlantı Ayarları
# DİKKAT: '123456' yerine PostgreSQL kurarken belirlediğin kendi şifreni yaz!
DB_USER = "postgres"
DB_PASS = "123456"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "churn_db"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 2. Veri Setini Çekme (IBM Telco Customer Churn Resmi Kaynağı)
url = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
print("Veri seti indiriliyor...")
df = pd.read_csv(url)

# 3. Temel Veri Temizliği ve Sütun Eşleştirme
# TotalCharges sütununda yeni müşteriler için boşluk (" ") karakteri vardır, bunu sayıya çevirip 0 yapıyoruz
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)

# CSV sütun isimlerini PostgreSQL tablomuzdaki (snake_case) isimlerle eşleştiriyoruz
column_mapping = {
    "customerID": "customer_id",
    "gender": "gender",
    "SeniorCitizen": "senior_citizen",
    "Partner": "partner",
    "Dependents": "dependents",
    "tenure": "tenure",
    "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines",
    "InternetService": "internet_service",
    "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection",
    "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "Contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "TotalCharges": "total_charges",
    "Churn": "churn"
}
df = df.rename(columns=column_mapping)

# 4. Veriyi PostgreSQL'e Aktarma
print("Veriler PostgreSQL 'customers' tablosuna yazılıyor...")
df.to_sql("customers", engine, if_exists="append", index=False)

print(f"Başarılı! Toplam {len(df)} müşteri kaydı veritabanına aktarıldı.")