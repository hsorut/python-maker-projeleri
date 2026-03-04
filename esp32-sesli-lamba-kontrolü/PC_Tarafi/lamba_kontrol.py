import speech_recognition as sr
import serial
import time
import argparse
import logging
import sys

# --- Loglama Ayarları ---
# Profesyonel, zaman damgalı loglar
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S',
    handlers=[
        logging.StreamHandler(sys.stdout) # Terminale yazdır
    ]
)
logger = logging.getLogger(__name__)

# --- Ayarlar ---
ANAHTAR_AC = "aç"
ANAHTAR_KAPAT = "kapat"

BAUD_RATE = 9600
KOMUT_AC = b"AC\n"
KOMUT_KAPAT = b"KAPAT\n"

def baslat_baglanti(port, baud):
    """ESP32 ile seri port bağlantısını başlatmayı dener."""
    try:
        ser = serial.Serial(port, baud, timeout=1)
        logger.info(f"Port başarıyla açıldı ({port}). ESP32'nin hazır olması bekleniyor...")
        time.sleep(2) # ESP32'nin kendine gelmesi için
        ser.flush()
        logger.info("ESP32 bağlantısı hazır.")
        return ser
    except serial.SerialException as e:
        logger.error(f"Port açılamadı: {port} - Hata Detayı: {e}")
        logger.info("--- ÇÖZÜM ADIMLARI ---")
        logger.info("1. ESP32'nin USB ile bilgisayara doğru şekilde bağlı olduğundan emin olun.")
        logger.info(f"2. Doğru portu ({port}) seçtiğinizi kontrol edin.")
        logger.info("3. KRİTİK: Thonny IDE veya başka bir program bu portu şu anda kullanıyor olabilir.")
        logger.info("   Lütfen Thonny IDE'deki 'Stop/Disconnect' (Kırmızı buton) düğmesine basarak portu serbest bırakın.")
        return None

def ana_dongu(ser):
    """Sesi dinleme, metne çevirme ve ESP32'ye komut gönderme ana döngüsü."""
    r = sr.Recognizer()
    
    try:
        mic = sr.Microphone()
    except OSError as e:
         logger.critical(f"Mikrofon bulunamadı veya erişilemiyor: {e}")
         logger.info("Lütfen bilgisayarınıza geçerli bir mikrofon bağlayın veya varsayılan kayıt aygıtınızı kontrol edin.")
         return

    logger.info("Mikrofon ortam gürültüsüne göre kalibre ediliyor... (1 saniye sessiz kalın)")
    try:
        with mic as source:
             r.adjust_for_ambient_noise(source, duration=1)
        logger.info("Kalibrasyon tamamlandı. Sesli komutlar dinleniyor...")
    except Exception as e:
         logger.error(f"Kalibrasyon sırasında beklenmeyen hata: {e}")
         return


    try:
        while True:
            logger.info("--- DİNLENİYOR ---")
            try:
                with mic as source:
                    audio = r.listen(source, timeout=5, phrase_time_limit=5)
            except sr.WaitTimeoutError:
                # 5 saniye boyunca sessizlik olursa buraya düşer, döngüye devam eder.
                continue
            except Exception as e:
                logger.error(f"Ses dinleme başarısız oldu: {e}")
                time.sleep(1)
                continue

            try:
                # Sesi Google Cloud API ile metne dönüştür
                text = r.recognize_google(audio, language="tr-TR").lower()
                logger.info(f"Ses Algılandı (Metin): '{text}'")

                # --- KARAR VERME ---
                if ANAHTAR_AC in text:
                    logger.info("Komut Algılandı: [AÇ] -> ESP32'ye sinyal gönderiliyor...")
                    # Eğer seri bağlantı kazara koptuysa hata vermesini önleyelim
                    if ser and ser.is_open:
                        try:
                            ser.write(KOMUT_AC)
                        except serial.SerialException as e:
                            logger.error(f"ESP32'ye veri gönderilirken bağlantı koptu: {e}")
                            break # Döngüden çık ve programı bitir
                
                elif ANAHTAR_KAPAT in text:
                    logger.info("Komut Algılandı: [KAPAT] -> ESP32'ye sinyal gönderiliyor...")
                    if ser and ser.is_open:
                        try:
                             ser.write(KOMUT_KAPAT)
                        except serial.SerialException as e:
                             logger.error(f"ESP32'ye veri gönderilirken bağlantı koptu: {e}")
                             break
                else:
                    logger.info("Geçerli bir anahtar kelime ('aç' veya 'kapat') bulunamadı.")

            except sr.UnknownValueError:
                 logger.warning("Mikrofondan gelen ses anlaşılamadı (çok sessiz veya gürültülü olabilir).")
            except sr.RequestError as e:
                 logger.error(f"Google Servislerine ulaşılamıyor (İnternet bağlantınızı kontrol edin): {e}")
            except Exception as e:
                 logger.error(f"Metne çeviri sırasında beklenmeyen bir hata oluştu: {e}")

    except KeyboardInterrupt:
        logger.info("Kullanıcı (Ctrl+C) tarafından program sonlandırılıyor...")
    finally:
        # Program kapanırken her durumda bağlantıyı güvenli bir şekilde kapat
        if ser and ser.is_open:
            logger.info("Çıkış yapılıyor: Güvenlik amacıyla lamba kapatılıyor...")
            try:
                ser.write(KOMUT_KAPAT)
                ser.flush()
                # Biraz bekle ki komut ESP32'ye gitmeden port kapanmasın
                time.sleep(0.5) 
                ser.close()
                logger.info("Seri port başarıyla kapatıldı.")
            except Exception as e:
                 logger.error(f"Kapanış sırasında port hatası: {e}")

if __name__ == "__main__":
    # --- Argüman Ayrıştırma (Terminalden port alma) ---
    parser = argparse.ArgumentParser(description="Sesli komutları dinleyerek ESP32 üzerindeki LED'i kontrol eden Python betiği.")
    parser.add_argument(
        '-p', '--port', 
        type=str, 
        default='COM3', # Varsayılan portu Windows için COM3 bırakıyoruz
        help="ESP32'nin bağlı olduğu Seri Port (Örn: COM3, /dev/ttyUSB0). Varsayılan: COM3"
    )
    args = parser.parse_args()

    esp32_port = args.port
    
    logger.info("="*40)
    logger.info("Python Sesli Kontrol İstemi Başlatılıyor")
    logger.info(f"Hedef Port: {esp32_port}")
    logger.info("="*40)

    seri_port = baslat_baglanti(esp32_port, BAUD_RATE)
    
    if seri_port:
        ana_dongu(seri_port)
    else:
         logger.critical("Bağlantı kurulamadı, program başlatılamıyor.")
