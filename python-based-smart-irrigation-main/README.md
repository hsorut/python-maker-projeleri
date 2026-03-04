#  Akıllı Tarım Sistemi (Full-Python Mimarisi)

Bu proje, toprak nemini sürekli olarak izleyen ve bitkilerin suya ihtiyacı olduğunda otomatik olarak su pompasını devreye sokan modern bir akıllı tarım otomasyonudur. 

Geleneksel Arduino C++ kodlaması yerine; tamamen Python dilinin gücü kullanılarak, uçtan uca (MicroPython + Python) **"Full-Python"** bir vizyonla yeniden tasarlanmıştır. Bu sayede kodun okunabilirliği artırılmış, geliştirme süreci hızlandırılmış ve hata ayıklama yetenekleri en üst düzeye çıkarılmıştır.

Sistem enerjisi verildiği anda **"Tak-Çalıştır" (Plug-and-Play)** mantığıyla çalışmaya başlar.

##  Proje Mimarisi

*   **ESP32 (Sensör ve Aktüatör Katmanı):** Toprak nemini ölçer ve röle kontrolünü sağlar (MicroPython).
*   **PC/Sunucu (Kontrol Katmanı):** ESP32'den gelen verileri okur, loglar ve duruma göre eylem kararı vererek ESP32'ye komut yollar (Pyserial + logging).

## Donanım Listesi

*   ESP32 Geliştirme Kartı
*   Analog Toprak Nemi Sensörü
*   5V/12V Röle Modülü (Su pompasını kontrol etmek için)
*   Su Pompası ve uygun hortumlar
*   Harici Güç Kaynağı (Pompa ve röle için)
*   Jumper Kablolar

##  Kurulum ve Çalıştırma

Donanım pin bağlantıları, MicroPython kurulum aşamaları ve kritik uyarılar için lütfen detaylı rehberi inceleyin:

 [**KURULUM_REHBERI.md Okumak İçin Tıklayın**](KURULUM_REHBERI.md)