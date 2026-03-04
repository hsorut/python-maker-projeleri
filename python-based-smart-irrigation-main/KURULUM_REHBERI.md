# 🛠️ Kurulum Rehberi ve Pin Bağlantıları

Bu belge, **ESP32 Akıllı Tarım Sistemi** projesini sıfırdan kurmanız için gerekli donanım bağlantılarını, yazılım araçlarını ve dikkat etmeniz gereken hayati uyarıları içermektedir.

---

## ⚠️ KRİTİK DONANIM UYARILARI

> [!CAUTION]
> **ASLA** su pompasının güç beslemesini doğrudan ESP32 pinleri (3.3V, 5V, GND) üzerinden almayın! Pompalar ilk kalkış anında (inrush current) yüksek akım çekerler. Bu durum ESP32'nin anında yanmasına ve bilgisayarınızın USB portunun zarar görmesine neden olabilir.

> [!IMPORTANT]
> - Pompa için daima **harici bir güç adaptörü** (örneğin pil yatağı veya 5V/12V adaptör) kullanın.
> - ESP32'nin GND (Toprak) hattı ile harici güç kaynağının GND hattını (röle üzerinden veya ortak bağlantıdan geçiyorsa) **ortaklamayı** unutmayın, aksi takdirde sinyaller doğru algılanmayabilir.

---

## 🔌 Pin Bağlantı Şeması

| Bileşen | Pin/Bacak | ESP32 Karşılığı | Açıklama |
| :--- | :--- | :--- | :--- |
| **Toprak Nemi Sensörü** | VCC | 3.3V | Sensör beslemesi |
| | GND | GND | Toprak bağlantısı |
| | A0 (Analog Çıkış)| **Pin 32** | ADC (Analog Okuma) pini |
| **Röle Modülü** | VCC / DC+ | 5V (veya VIN) | Röle kontrol devresi beslemesi |
| | GND / DC- | GND | Toprak bağlantısı |
| | IN / Sinyal | **Pin 5** | Pompayı tetikleyen dijital dijital çıkış (Active-LOW varsayıldı) |

---

## 💻 Yazılım Kurulumu (MicroPython & Thonny IDE)

Proje Arduino C++ yerine **MicroPython** kullanmaktadır. ESP32'ye kod yüklemek için Arduino IDE yerine **Thonny IDE** kullanacağız.

### 1. Thonny IDE Kurulumu ve Firmware Yükleme

1.  [Thonny IDE](https://thonny.org/)'yi bilgisayarınıza indirin ve kurun.
2.  ESP32'nizi USB ile bilgisayara bağlayın.
3.  Thonny IDE'yi açın: `Araçlar` -> `Seçenekler` -> `Yorumlayıcı` (Tools -> Options -> Interpreter) sekmesine gidin.
4.  Çevirici olarak **MicroPython (ESP32)** seçin ve portu belirleyin (Windows'ta `COMX`, Mac/Linux'ta `/dev/ttyUSBX`).
5.  Aynı pencerede "Cihazı yükle veya güncelle" (Install or update firmware) butonuna tıklayın ve resmi [micropython.org/download/esp32](https://micropython.org/download/esp32) adresinden indirdiğiniz en güncel `.bin` dosyasını ESP32'ye flashlayın.

### 2. MicroPython Kodunu ESP32'ye Yükleme

1.  Thonny IDE üzerinden `ESP32_Tarafi/main.py` dosyasını açın.
2.  Dosyayı `Farklı Kaydet` (Save As) seçeneğiyle **Doğrudan ESP32'nin içerisine (MicroPython device)** `main.py` adıyla kaydedin.
3.  ESP32 açıldığında otomatik olarak `main.py` dosyasını çalıştıracaktır (Plug-and-play).

---

## 🚀 PC Kontrol Kodunu (Python) Çalıştırma

> [!WARNING]
> Python kodunu çalıştırmadan önce **Thonny IDE'yi veya Seri Port (REPL) ekranını KAPATTIĞINIZDAN** emin olun! İki program aynı anda tek bir COM portunu kullanamaz. Aksi takdirde `PermissionError` veya `Erişim Engellendi` hataları alırsınız.

### 1. Gerekli Kütüphaneleri Yükleme

Terminali veya Komut İstemcisini (CMD/PowerShell) açın ve projenin bulunduğu klasöre (`PC_Tarafi/`) gidip şu komutu çalıştırın:
```bash
pip install -r requirements.txt
```

### 2. PC Dinleyici Kodunu Başlatma

Aşağıdaki komut yardımıyla ESP32'nizin takılı olduğu COM portunu (örneğin COM3) belirterek Python betiğini çalıştırın:
```bash
python tarim_python.py --port COM3
```
*Mac/Linux için:*
```bash
python3 tarim_python.py --port /dev/ttyUSB0
```

Eğer her şeyi doğru yaptıysanız, terminal üzerinde zaman damgalı log çıktılarında sensör verilerini ve sulama komutlarını canlı olarak göreceksiniz.
