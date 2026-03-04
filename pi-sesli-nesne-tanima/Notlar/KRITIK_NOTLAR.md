# Proje: Basit Nesne Tanıma Sistemi (TFLite)
**Konu:** Sorunsuz Çalıştırma İçin EN Kritik Kontrol Noktaları

**BU PROJE ÇOK KARMAŞIKTIR. ÇALIŞMAZSA SEBEP MUHTEMELEN BU 5 MADDEDEN BİRİDİR:**

---

## 1. KRİTİK NOKTA: TFLITE-RUNTIME KURULUMU
Bu, hatanın 1 numaralı sebebidir. `pip install tflite-runtime` KOMUTU ÇALIŞMAZ.
README dosyasındaki "FAZ 1, Adım 5" bölümünü harfiyen uygulamalısınız.
Google'ın TFLite sayfasından Pi'nizin işletim sistemine (örn: Bullseye), mimarisine (örn: aarch64) ve Python sürümüne (örn: 3.9) uygun olan ".whl" dosyasını bulup `pip install [dosya_adi].whl` komutuyla kurmanız ZORUNLUDUR.

---

## 2. KRİTİK NOKTA: MODEL DOSYALARI
`nesne_tanima.py` kodunun çalışması için "FAZ 2"de belirtilen iki dosyaya ihtiyacı vardır:
1. `detect.tflite` (Modelin kendisi)
2. `labelmap.txt` (Modelin etiket haritası)

Bu iki dosya, .py dosyasıyla AYNI KLASÖRDE olmalıdır.

---

## 3. KRİTİK NOKTA: SES SİSTEMİ (gTTS ve Pygame)
* **gTTS**: Google Text-to-Speech kütüphanesi, ses dosyalarını (`.mp3`) oluşturmak için İNTERNET BAĞLANTISI GEREKTİRİR. Pi'niz internete bağlı değilse ses üretemez.
* **PYGAME**: Pygame'in sesi çalabilmesi için "FAZ 1, Adım 3"teki (`sudo apt-get install libsdl2-mixer-2.0-0`) sistem kütüphanesine ihtiyacı vardır.
* **SES ÇIKIŞI**: Pi'nizin sesi HDMI'dan mı yoksa 3.5mm jak'tan mı verdiğinden emin olun. (Sağ üstteki ses simgesinden ayarlanır).

---

## 4. KRİTİK NOKTA: PERFORMANS (YAVAŞLIK)
Bu proje, Raspberry Pi (özellikle Pi 3 veya daha eskisi) için çok ağır bir yüktür. 
* Kameradan saniyede 3-5 kare (FPS) alıyorsanız bu NORMALDİR.
* Proje "donmuş" gibi görünebilir, ancak aslında arka planda kareyi işliyordur.
* Daha iyi performans için Pi 4 veya Pi 5 kullanın.

---

## 5. KRİTİK NOKTA: KAMERA AYARLARI
*(Diğer projelerle aynı)*
`sudo raspi-config` -> `Interface Options` -> `Camera` -> "Enable" yapılmalı ve Pi yeniden başlatılmalıdır.
