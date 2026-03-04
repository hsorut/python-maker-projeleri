import serial
import time
import argparse
import logging
import sys

# --- LOGGING AYARLARI ---
# Konsola zaman damgalı ve seviyeli (INFO, WARNING, ERROR) log basmak için yapılandırma
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

NEM_ESIGI = 700  
# ESP32 ile aynı baud rate olmalıdır
BAUD_RATE = 115200

def parse_arguments():
    """Komut satırı argümanlarını (ör: --port COM3) işler."""
    parser = argparse.ArgumentParser(description="ESP32 Akıllı Tarım Sistemi PC Kontrolcüsü")
    parser.add_argument(
        '--port', 
        type=str, 
        required=True, 
        help="Lütfen ESP32'nin bağlı olduğu COM portunu belirtin. Örn: --port COM3"
    )
    return parser.parse_args()

def baslat_baglanti(port, baud):
    """Seri port bağlantısını başlatmayı dener."""
    try:
        ser = serial.Serial(port, baud, timeout=2)
        logging.info(f"{port} portu {baud} baud rate ile açıldı. ESP32'den veri bekleniyor...")
        time.sleep(2) 
        return ser
    except serial.SerialException as e:
        logging.error(f"Port açılamadı ({port}). Hata detayları: {e}")
        logging.warning("ESP32'nin bağlı olduğundan emin olun.")
        logging.warning("Thonny IDE'nin REPL (Seri Port Ekranı) Cisim tarafından meşgul OLMADIĞINDAN emin olun.")
        return None

def ana_dongu(ser):
    """Ana veri okuma ve karar verme döngüsü. Hatalara karşı dayanıklı yapı (robust)."""
    sulama_durumu = False 
    
    try:
        while True:
            try:
                # Satırı oku
                line = ser.readline()
                if not line:
                    continue
                
                # Veriyi stringe çevir
                data_str = line.decode('utf-8').strip()
                
                if not data_str.startswith("NEM:"):
                    # Bu satır "NEM:" ile başlamıyorsa salla (örn. ESP32'nin kendi boot logları olabilir)
                    continue 

                # Ön eki kesip değeri al
                nem_str = data_str.split(':')[1] 
                nem_degeri = int(nem_str)
                
                logging.info(f"Sensör Verisi Alındı: Toprak Nem Düzeyi = {nem_degeri}")

                # --- KARAR VERME VE ESP32'YE KOMUT GÖNDERME ---
                if nem_degeri > NEM_ESIGI: 
                    if not sulama_durumu: 
                        logging.warning(f"Nem seviyesi ({nem_degeri}) kritik eşiği ({NEM_ESIGI}) aştı!")
                        logging.info("Röle tetikleniyor... [SULA komutu ESP32'ye gönderiliyor]")
                        ser.write(b"SULA\n") 
                        # Komutun gittiğinden emin olmak için tamponu temizle (flush)
                        ser.flush()
                        sulama_durumu = True
                
                else: 
                    if sulama_durumu: 
                        logging.info(f"Nem normale döndü ({nem_degeri}).")
                        logging.info("Pompa durduruluyor... [DUR komutu ESP32'ye gönderiliyor]")
                        ser.write(b"DUR\n") 
                        ser.flush()
                        sulama_durumu = False

            except UnicodeDecodeError:
                logging.error(f"Geçersiz karakterler (Decode Error). Ham Veri: {line}")
            except IndexError:
                logging.error(f"Veri formatı uyuşmuyor (NEM: formati bozuk). Veri str: {data_str}")
            except ValueError:
                logging.error(f"Nem değeri tam sayıya çevrilemedi. Hatalı kısım: '{nem_str}'")
            except serial.SerialTimeoutException:
                logging.error("Seri porta yazma zaman aşımına uğradı (Timeout). Cihaz kopmuş olabilir.")
            except serial.SerialException as e:
                # Bağlantı aniden koparsa (Kablo çıkması vb.)
                logging.critical(f"Seri port iletişimi KOPTU! Hata: {e}")
                logging.info("Yeniden bağlanma denenmiyor. Lütfen programı yeniden başlatın.")
                break # Döngüden çık
            except Exception as e:
                logging.error(f"Beklenmedik döngü hatası: {e}", exc_info=True)

    except KeyboardInterrupt:
        logging.info("Kullanıcı (Ctrl+C) programı sonlandırdı.")
    finally:
        # Program ne sebeple kapanırsa kapansın, pompayı güvenli bir şekilde kapatmaya çalış
        if ser and ser.is_open:
            logging.info("Sistem kapatılıyor. Pompa güvenlik amaçlı DURDURULUYOR...")
            try:
                ser.write(b"DUR\n")
                ser.flush()
            except Exception as e:
                logging.error(f"Çıkış yaparken komut gönderilemedi: {e}")
            finally:
                ser.close()
                logging.info(f"Seri port '{ser.name}' güvenli bir şekilde kapatıldı.")

if __name__ == "__main__":
    args = parse_arguments()
    seri_port = baslat_baglanti(args.port, BAUD_RATE)
    
    if seri_port:
        ana_dongu(seri_port)
    else:
        logging.critical("Sistem başlatılamadı. Kapatılıyor.")
        sys.exit(1)
