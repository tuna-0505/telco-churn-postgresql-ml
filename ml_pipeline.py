import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# 1. PostgreSQL Bağlantısı
DB_USER = "postgres"
DB_PASS = "123456"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "churn_db"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 2. Veriyi Doğrudan SQL Sorgusu ile PostgreSQL'den Çekme
print("1. Veriler PostgreSQL 'customers' tablosundan çekiliyor...")
query = "SELECT * FROM customers;"
df = pd.read_sql(query, engine)
print(f"   Çekilen toplam kayıt sayısı: {len(df)}")

# 3. Özellikler (X) ve Hedef Değişkeni (y) Ayırma
customer_ids = df["customer_id"]
X = df.drop(columns=["customer_id", "churn"])
y = df["churn"].map({"Yes": 1, "No": 0})

# Sayısal ve kategorik sütunları belirleme
numeric_cols = ["senior_citizen", "tenure", "monthly_charges", "total_charges"]
categorical_cols = [col for col in X.columns if col not in numeric_cols]

# Eğitim ve Test seti ayrımı (%80 Eğitim, %20 Test)
X_train, X_test, y_train, y_test, ids_train, ids_test = train_test_split(
    X, y, customer_ids, test_size=0.2, random_state=42, stratify=y
)

# 4. Ön İşleme ve Model Pipeline Kurulumu
preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
    ]
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(n_estimators=100, random_state=42)),
    ]
)

# 5. Modeli Eğitme ve Değerlendirme
print("2. Random Forest modeli eğitiliyor...")
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred)
rec = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print("\n--- MODEL PERFORMANS METRİKLERİ ---")
print(f"Accuracy  (Doğruluk)  : {acc:.4f}")
print(f"Precision (Kesinlik)  : {prec:.4f}")
print(f"Recall    (Duyarlılık): {rec:.4f}")
print(f"F1-Score              : {f1:.4f}")
print("-----------------------------------\n")

# 6. Tahminleri PostgreSQL 'churn_predictions' Tablosuna Geri Yazma
print("3. Tahmin sonuçları PostgreSQL 'churn_predictions' tablosuna kaydediliyor...")

# Tekrar çalıştırıldığında mükerrer kayıt oluşmaması için tabloyu temizliyoruz
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE churn_predictions RESTART IDENTITY;"))

predictions_df = pd.DataFrame({
    "customer_id": ids_test.values,
    "predicted_churn": y_pred,
    "churn_probability": y_prob.round(4),
    "model_name": "RandomForestClassifier"
})

predictions_df.to_sql("churn_predictions", engine, if_exists="append", index=False)
print(f"Başarılı! {len(predictions_df)} test müşterisinin tahmini veritabanına kaydedildi.")