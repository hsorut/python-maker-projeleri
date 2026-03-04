# Full-Python Akıllı Lamba Sistemi (ESP32 + PC)

Bu proje, bilgisayarınızdan mikrofon aracılığıyla alınan sesli komutları yorumlayıp, USB seri port üzerinden **ESP32** mikrodenetleyicisine ileterek bir lambayı kontrol eden "Full-Python" bir mimaridir.

Yapay zeka ses işleme kısımları güçlü masaüstü işlemcisinde (`PC_Tarafi`), donanım kontrol mekanizması ise hafif ve hızlı bir MicroPython betiğiyle ESP32'de (`ESP32_Tarafi`) çalışmaktadır.

## 🚀 Özellikler
* **MicroPython Gücü:** C++ donanım yükü yerine tamamen Python ekosistemiyle uçtan uca haberleşme.
* **Gelişmiş Hata Yönetimi:** İnternet ve mikrofon kesintilerinde kendi kendini kurtaran ve çökmeyen "try-except" mimarisi.
* **Dinamik Port:** Terminal üzerinden `--port` argümanı ile hedef aygıtı dinamik seçebilme.

## � Kurulum ve Kullanım
Sistemi kurmak, gerekli kütüphaneleri yüklemek, ESP32'ye kodu atmak ve olası haberleşme kilitlenmesi (geliştirici ortamı port çakışmaları) gibi durumları çözmek için lütfen detaylı rehberimizi okuyun:

👉 **[Kurulum, Kullanım ve Çözüm Rehberi (KURULUM_REHBERI.md)](KURULUM_REHBERI.md)**