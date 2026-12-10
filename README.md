# Müşteri Kayıp Tahmini (Telco Customer Churn) - PostgreSQL & ML Entegrasyonu

Bu proje, telekomünikasyon sektörü müşteri verilerini ilişkisel bir veritabanında (PostgreSQL) depolayan, Python ile veritabanından doğrudan veri çekerek makine öğrenmesi modeli eğiten ve üretilen kayıp (churn) tahminlerini tekrar veritabanına kaydeden uçtan uca (end-to-end) bir veri bilimi uygulamasıdır.

## Mimari Akış

1. **Veri Kaynağı & ETL (`load_data.py`):** IBM Telco Customer Churn veri seti (7.043 kayıt) temizlenerek SQLAlchemy aracılığıyla PostgreSQL `customers` tablosuna aktarılır.
2. **İlişkisel Veritabanı (`PostgreSQL`):**
   - `customers`: Müşteri demografik bilgileri, hizmet abonelikleri ve fatura verileri.
   - `churn_predictions`: `customer_id` üzerinden yabancı anahtar (Foreign Key) ile bağlı model tahmin sonuçları ve kayıp olasılıkları.
3. **Makine Öğrenmesi Pipeline (`ml_pipeline.py`):**
   - Veriler SQL sorgusu ile çekilir.
   - Sayısal veriler `StandardScaler`, kategorik veriler `OneHotEncoder` ile işlenir.
   - `RandomForestClassifier` modeli eğitilir ve test seti tahminleri `churn_predictions` tablosuna yazılır.

## Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
   5. Görsel analiz panelini (Streamlit) başlatın:
   ```bash
   streamlit run app.py
## 📝 Technical Blog Post
Read the full architectural walkthrough on Dev.to: [Building an End-to-End Customer Churn Prediction System with PostgreSQL and Python](https://dev.to/tunahan_mutlu_be7e0ea064b/building-an-end-to-end-customer-churn-prediction-system-with-postgresql-and-python-189d)
## 📝 Technical Blog Post & 🎥 Demo Video
   - **Technical Article (Dev.to):** [Building an End-to-End Customer Churn Prediction System with PostgreSQL and Python](https://dev.to/tunahan_mutlu_be7e0ea064b/building-an-end-to-end-customer-churn-prediction-system-with-postgresql-and-python-189d)
   - **Live System Walkthrough (YouTube):** [Watch Demo Video](https://youtu.be/iRyfzEyT_dY?si=qJsTmD9QETeAMP9Y)
