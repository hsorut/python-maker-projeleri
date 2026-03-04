# 🛠️ Kurulum Rehberi ve Kritik Notlar

Bu rehber, **Akıllı İklim Uyarısı** sistemini baştan sona kurmanızı, gerekli donanım pin bağlantılarını yapmanızı ve olası port hatalarından kaçınmanızı sağlar.

---

## 🏗️ 1. ESP32 (Cihaz) Tarafının Hazırlanması

Donanımınızı kurduktan sonra kodu yüklemek için hafif ve kullanışlı **Thonny IDE** kullanacağız.

1.  Thonny IDE'yi indirin, ESP32 cihazınızı USB ile bilgisayara bağlayın.
2.  Sağ alt menüden yorumlayıcıyı **MicroPython (ESP32)** olarak ve cihazın bağlı olduğu portu seçin.
3.  **I2C LCD Kütüphaneleri:** Standart MicroPython dışında, ekran kullanımı için `lcd_api.py` ve `esp8266_i2c_lcd.py` sürücülerinin indirilip aynen ESP32 kök dizinine yüklenmesi zorunludur.
4.  Proje klasöründeki `ESP32_Tarafi/main.py` dosyasını ESP32'nin içerisine (adını değiştirmeden) kaydedin. Cihaz güç aldığı an otomatik çalışacaktır.

---

## 🪛 2. Donanım Pin Bağlantıları

ESP32 kartında kullanılmış olan standart pin haritası aşağıdaki gibidir:

*   **DHT11 Sensörü (Sıcaklık/Nem):**
    *   VCC $\rightarrow$ 3.3V / 5V
    *   GND $\rightarrow$ GND
    *   DATA $\rightarrow$ **Pin 4**
*   **I2C 16x2 LCD Ekran:**
    *   VCC $\rightarrow$ 5V
    *   GND $\rightarrow$ GND
    *   SDA $\rightarrow$ **Pin 21**
    *   SCL $\rightarrow$ **Pin 22**
*   **Aktif Buzzer:**
    *   Uzun Bacak (+) $\rightarrow$ **Pin 5**
    *   Kısa Bacak (-) $\rightarrow$ GND

---

## 💻 3. PC (Bilgisayar) Tarafının Hazırlanması

1.  Bilgisayarınızda Terminal (Komut İstemi) açın ve gerekli bağımlılıkları yükleyin:
    ```bash
    pip install -r PC_Tarafi/requirements.txt
    ```
2.  Uyarı sistemini terminal üzerinden cihazın bağlı olduğu port numarasıyla başlatın:
    ```bash
    python PC_Tarafi/ortam_izleme.py --port COM3
    ```
    *(Windows için `COM3`, `COM4` vb. Mac/Linux için `/dev/ttyUSB0` vb. kullanın.)*

---

## ⚠️ 4. KRİTİK UYARI: Thonny IDE Seri Port Çakışması

Sistem, MicroPython'ın kullandığı mevcut USB portu (REPL) üzerinden PC ile haberleşmektedir. Hem Thonny IDE'nin arkada açık kalması hem de PC'deki `ortam_izleme.py` kodunun aynı porta bağlanmaya çalışması **"Port Access Denied / Erişim Engellendi"** hatalarına yol açar.

> **❗️ ZORUNLU İŞLEM:**  
> Thonny IDE'de `main.py` ve diğer dosyaları cihaza yükledikten sonra, Python PC izleme betiğini (`ortam_izleme.py`) çalıştırmadan önce **MUTLAKA** Thonny IDE üzerinden cihazın bağlantısını kesin (*Disconnect*) veya **IDE'yi tamamen kapatın**.
