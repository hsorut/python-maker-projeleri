import serial
import time
import argparse
import logging
import sys

# --- Ayarlar ---
SICAKLIK_ESIGI = 28.0  
VARSAYILAN_BAUD_RATE = 115200 # ESP32 REPL varsayılan baud rate

# Logging yapılandırması
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def baslat_baglanti(port, baud):
    """Seri port bağlantısını başlatmayı dener."""
    try:
        logging.info(f"{port} portu ({baud} baud) açılıyor...")
        ser = serial.Serial(port, baud, timeout=2) 
        logging.info(f"{port} portu başarıyla açıldı. ESP32 verisi bekleniyor...")
        time.sleep(2)  # Bağlantının oturması için bekle
        return ser
    except serial.SerialException as e:
        logging.error(f"Port açılamadı ({port}). Hata detayı: {e}")
        logging.info("ESP32'nin bağlı olduğundan, doğru portu seçtiğinizden ve Thonny gibi başka bir programın portu kullanmadığından emin olun.")
        return None

def ana_dongu(ser):
    """Ana veri okuma ve karar verme döngüsü."""
    alarm_durumu = False 
    try:
        while True:
            try:
                line = ser.readline()
                if not line:
                    continue
                
                try:
                    data_str = line.decode('utf-8', errors='replace').strip()
                except UnicodeDecodeError:
                    logging.warning("Çözülemeyen veri alındı (Unicode hatası).")
                    continue
                
                # Sadece T: ile başlayan satırları işle
                if not data_str.startswith("T:"):
                    # Cihazdan gelen diğer mesajları da logla
                    if data_str:
                        logging.debug(f"Cihaz Mesajı: {data_str}")
                    continue 

                parts = data_str.split(',')
                if len(parts) != 2:
                    logging.warning(f"Eksik veya hatalı formatta veri: {data_str}")
                    continue
                
                try:
                    temp_str = parts[0].split(':')[1] 
                    sicaklik = float(temp_str)
                    
                    nem_str = parts[1].split(':')[1]  
                    nem = float(nem_str)
                except (IndexError, ValueError) as e:
                    logging.warning(f"Veri ayrıştırma hatası: {data_str} -> {e}")
                    continue
                
                logging.info(f"Sıcaklık: {sicaklik:.1f}°C, Nem: {nem:.1f}%")

                # --- Karar Verme ---
                if sicaklik > SICAKLIK_ESIGI:
                    if not alarm_durumu: 
                        logging.warning(f"UYARI! Sıcaklık ({sicaklik}°C) eşik değerini ({SICAKLIK_ESIGI}°C) aştı!")
                        ser.write(b"ALARM\n") 
                        ser.flush()  # Tamamen gönderildiğinden emin ol
                        alarm_durumu = True
                
                else: 
                    if alarm_durumu: 
                        logging.info("Sıcaklık normale döndü. Alarm kapatılıyor.")
                        ser.write(b"NORMAL\n")
                        ser.flush()
                        alarm_durumu = False

            except serial.SerialException as e:
                logging.error(f"Seri port iletişim hatası: {e}")
                break
            except Exception as e:
                logging.error(f"Beklenmedik bir hata oluştu: {e}")

    except KeyboardInterrupt:
        logging.info("Program kullanıcı tarafından sonlandırıldı.")
    finally:
        if ser and ser.is_open:
            logging.info("Çıkış yapılıyor... Buzzer kapatılıyor.")
            try:
                ser.write(b"NORMAL\n") 
                ser.flush()
                ser.close()
                logging.info("Seri port kapatıldı.")
            except Exception as e:
                logging.error(f"Kapatma sırasında hata: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ESP32 Ortam İzleme Sistemi")
    parser.add_argument("--port", type=str, required=True, help="ESP32'nin bağlı olduğu seri port (Örn: COM3 veya /dev/ttyUSB0)")
    parser.add_argument("--baud", type=int, default=VARSAYILAN_BAUD_RATE, help=f"Baud rate (Varsayılan: {VARSAYILAN_BAUD_RATE})")
    
    args = parser.parse_args()

    seri_port = baslat_baglanti(args.port, args.baud)
    if seri_port:
        ana_dongu(seri_port)
    else:
        sys.exit(1)
