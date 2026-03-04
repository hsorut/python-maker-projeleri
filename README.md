<div align="center">
  <h1>Python & Donanım Projeleri Mimarisi</h1>
  <p><b>Yapay Zeka, Nesne Tanıma, Makine Öğrenimi ve MicroPython Sistemleri</b></p>
</div>

Bu depo, Python'un donanım cihazları (ESP32, Raspberry Pi, Arduino) ve makine öğrenimi alanındaki esnekliğini gösteren portfolyo projelerini barındırmaktadır. Tüm projeler **Temiz Kod (Clean Code)** prensiplerine uygun, modüler ve kolay kurulabilir şekilde yapılandırılmıştır.

---

## Projeler Kataloğu

| Proje Adı | Teknolojiler | Kısa Açıklama |
| :--- | :--- | :--- |
| [**Smart Irrigation System**](./python-based-smart-irrigation-main/) | `Python`, `Arduino`, `ESP32` | Toprak nemini okuyan, seri port üzerinden tam kontrollü akıllı sulama altyapısı. |
| [**ESP32 Akıllı İklim Uyarısı**](./esp32-akilli-iklim-uyarisi/) | `MicroPython` | ESP32 ve DHT11 ile anlık ortam izleme; eşik değeri aşıldığında donanım/yazılım alarmı. |
| [**ESP32 Sesli Lamba Kontrolü**](./esp32-sesli-lamba-kontrolü/) | `MicroPython`, `PC Python` | PC mikrofondan alınan ses komutlarını işleyip ESP32 üzerindeki donanımları tetikleyen mimari. |
| [**Pi Sesli Nesne Tanıma**](./pi-sesli-nesne-tanima/) | `Raspberry Pi`, `TFLite` | Kamera akışı üzerinden TensorFlow Lite ile gerçek zamanlı nesne tespiti ve Python sesli bildirim sistemi. |
| [**IMDb Puan Tahmini**](./imdb-puan-tahmini/) | `Scikit-Learn`, `Streamlit` | Filmlere ait istatistiksel verilerden IMDb puanı hesaplayan makine öğrenimi modeli ve veri bilimi arayüzü. |

## Genel Mimari Standartları
* **Tam-Python (Full-Python) Yaklaşımı:** C++ yükünden kurtarılarak donanım kısımları **MicroPython** ile, ağır hesaplama kısımları standart PC/Linux **Python** ile yapılmıştır.
* **Tak & Çalıştır:** Otomatik port bulma (`argparse`), hata geridönüşü (`try-except` yedeklemeleri) ve profesyonel `logging` süreçleri mevcuttur.
* **Gelişmiş Dökümantasyon:** Her projenin kendi klasöründe detaylı kullanım rehberleri ve hazır bağımlılık (`requirements.txt`) listeleri bulunur. Her proje başlı başına kendi ayakları üstünde çalışan sistemlerdir.

---
<div align="center">
  <sub>Modern Python standartlarına uygun geliştirilmiştir.</sub>
</div>
