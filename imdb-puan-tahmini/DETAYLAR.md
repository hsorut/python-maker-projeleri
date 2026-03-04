# 📚 Proje Detayları ve Kurulum Rehberi

Bu belge, **IMDb Score Predictor** projesinin teknik detaylarını, kullanılacak veri setinin yapısını ve projeyi çalıştırmak için gerekli adımları içermektedir.

## 🚀 Kullanılan Teknolojiler

- **Python 3.x**: Ana programlama dili.
- **Streamlit**: Veri bilimi modeli için interaktif web arayüzü.
- **Scikit-learn**: Modelin eğitilmesi için **Linear Regression (Lineer Regresyon)** algoritması.
- **Pandas & NumPy**: Veri manipülasyonu ve ön işleme.
- **Matplotlib**: Sonuçların modern grafiklerle görselleştirilmesi.

---

## ⚙️ Detaylı Kurulum Adımları

Projeyi bilgisayarınızda çalıştırmak için aşağıdaki adımları sırasıyla takip edin:

### 1. Sanal Ortam (Virtual Environment) Oluşturun
Proje bağımlılıklarını izole bir şekilde kurmak için sanal ortamı oluşturun ve aktif edin:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Gerekli Kütüphaneleri Yükleyin
Tüm paketleri hızlıca projenize dahil edin:
```bash
pip install -r requirements.txt
```

### 3. Uygulamayı Başlatın
Streamlit sunucusunu ayağa kaldırarak web arayüzüne erişim sağlayın:
```bash
streamlit run app.py
```

---

## 📊 Veri Seti (CSV) Formatı

Uygulama çalıştıktan sonra modelin eğitilebilmesi için bir veri seti gerekmektedir (Projedeki `film_dataset.csv` örneğini kullanabilirsiniz). Yükleyeceğiniz CSV dosyası şu standart sütunlara sahip olmalıdır:

| Sütun Adı | Veri Türü | Örnek Veri | Açıklama |
| :--- | :--- | :--- | :--- |
| **Title** | Metin | *Inception* | Filmin adı (Tahmin modelinde kullanılmaz, sadece görselleştirmeler içindir). |
| **Genre** | Kategorik | *Sci-Fi* | Filmin ana türü. |
| **Duration** | Sayısal | *148* | Filmin toplam dakikası. |
| **Main_Actor_Popularity** | Sayısal | *9.5* | Başrol oyuncusunun popülerlik endeksi. |
| **IMDb_Rating** | Sayısal | *8.8* | Hedef değişken (Tahmin edilmek istenen puan). |
