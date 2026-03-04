# 🛠️ Kurulum, Kullanım ve Çözüm Rehberi

Proje temel yapısı gereği donanım ve yazılım olarak ikiye ayrılmıştır: Bilgisayarınız (`PC_Tarafi`) ve Mikrodenetleyiciniz (`ESP32_Tarafi`).

---

## 1. ESP32 ve MicroPython Kurulumu (Donanım)

Bilgisayar tarafındaki asistan kodumuzun haberleşebilmesi için, öncelikle ESP32'yi Python anlayacak hale getirmeliyiz:

1. Bilgisayarınıza [Thonny IDE](https://thonny.org/)'yi indirin ve kurun.
2. ESP32'nizi USB aracılığıyla bilgisayara bağlayın.
3. Thonny'de sağ alt köşedeki yorumlayıcı (interpreter) kısmına tıklayıp **"MicroPython (ESP32)"** ve uygun seri portu (Örn: COM3) seçin. *(Not: ESP32'nizde önceden MicroPython yoksa Thonny'nin "Install firmware" arayüzünden yükleme yapabilirsiniz).*
4. Bu projedeki `ESP32_Tarafi/main.py` dosyasını Thonny IDE ile açın.
5. `File -> Save As...` (Farklı Kaydet) menüsünden **MicroPython device** seçeneğini seçin ve dosya adını `main.py` olarak belirleyip cihazın içine kaydedin.
6. Son olarak kodu Thonny üzerinde çalıştırarak bağlantıyı sınayın.

---

## 2. PC Python Kurulumu (Yazılım)

Donanım komut dinlemeye hazır olduğunda PC'deki asistanı hazırlamalıyız:

1. Bilgisayarınızda Python 3.x sürümünün kurulu olduğundan emin olun.
2. Terminalinizi (veya CMD) açarak proje klasörü içindeki `PC_Tarafi` dizinine ilerleyin:
   ```bash
   cd PC_Tarafi
   ```
3. Ses tanıma ve seri haberleşme için gereken paketleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
   *(Eğer `PyAudio` kurulumunda hata alırsanız, `python -m pipwin install pyaudio` yöntemini kullanabilir veya sisteminize uygun wheel dosyasını internetten bulabilirsiniz).*

---

## 3. Sistemi Çalıştırma 🚨 (ÇOK ÖNEMLİ ADIM)

Cihaz kodlandı ve PC tarafının hazırlıkları bitti. Sistemi dinlemeye başlatalım:

**KRİTİK UYARI:** Python kodumuzun ESP32'nin bağlandığı USB portuna (COM) erişebilmesi için **Thonny IDE'deki kırmızı "Stop / Restart backend" (veya menüden Disconnect) düğmesine kesinlikle basmalısınız.** Aksi takdirde, Thonny IDE o portu meşgul ettiği için Python asistanınız "Permission Error" uyarısıyla çökebilir.

Port bağlantısını boşa çıkarttıktan sonra terminalinize geçin:

```bash
# ESP32 varsayılan portla (Örn: COM3) bağlı ise doğrudan:
python lamba_kontrol.py

# Aygıtınız (Örn: COM5) üzerinde çalışıyorsa:
python lamba_kontrol.py --port COM5
```

Terminal loglarında `"Kalibrasyon tamamlandı. Sesli komutlar dinleniyor..."` mesajını gördükten sonra mikrofona konuşabilirsiniz. Lamba tetiklenmesini görmek için `"ışığı aç"` veya `"lambayı kapat"` cümleleri kurabilirsiniz. Zaten ESP32 üzerindeki dahili Mavi LED (Genelde Pin 2) hareketinize karşılık verecektir.

---

# ⚠️ Sorun Giderme (Troubleshooting)

### Terminalde "Port Açılamadı / Access Denied" Hatası
Kodu çalıştırdığınız an seri port çakışması hatası veriyorsa bunun %99 sebebi **Thonny IDE**'nin hâlâ arka planda karta bağlı olmasıdır. Thonny'i kapatın veya Thonny konsolundaki "Kırmızı Butona" basıp kodlara izin verin.

### Mikrofon Kullanılamıyor Veya Yetersiz Dinleme
`SpeechRecognition` ilk 1 saniyede ortamın baz gürültüsünü filtrelemek için odanın temel frekansını dinler (`adjust_for_ambient_noise`). Program çalıştığında ilk 1-2 saniye kesinlikle sessiz kalın.

### Komut Anlaşılamadı (UnknownValueError)
Sadece "aç" diye bağırmak arka plandaki kapı çarpmasını, öksürüğü ya da ani bir sesi de sisteme "aç" şeklinde yansımasına teşvik eder. Kodda `"ışığı aç"` veya `"lambayı kapat"` gibi uzun kelime dizileri kullandık. Sesinizi bilgisayara tane tane ve uzun komutlarla iletmeye özen gösterin.
