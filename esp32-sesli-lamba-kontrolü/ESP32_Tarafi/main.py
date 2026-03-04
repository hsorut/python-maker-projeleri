import machine
import time

# --- Ayarlar ---
# ESP32 üzerindeki dahili LED genelde Pin 2'ye bağlıdır (Geliştirme kartına göre değişebilir)
LED_PIN = 2
LED = machine.Pin(LED_PIN, machine.Pin.OUT)

# UART (Seri Haberleşme) Ayarları
# ESP32'nin ana USB portu üzerinden (Thonny ile bağlandığımız port) 
# PC'den gelen verileri okumak için UART(0) kullanıyoruz.
# Baud rate PC tarafındaki Python kodu ile aynı olmalıdır.
uart = machine.UART(0, baudrate=9600)

def main():
    print("ESP32 MicroPython: Sistem Başlatılıyor...")
    
    # Başlangıçta LED'i kapalı tut
    LED.value(0)
    print("ESP32 Hazır. PC'den komut bekleniyor...")
    
    while True:
        # UART arabiriminde okunmayı bekleyen veri var mı?
        if uart.any():
            try:
                # Gelen bayt verisini tek satır olarak (yeni satıra kadar) oku
                raw_data = uart.readline()
                
                if raw_data:
                    # Gelen bayt verisini string'e çevir (decode) ve 
                    # başındaki/sonundaki boşlukları, özel karakterleri (\n, \r) temizle (strip)
                    command = raw_data.decode('utf-8').strip().upper()
                    
                    # --- KOMUT KONTROLÜ ---
                    if command == "AC":
                        LED.value(1)  # LED'i Yak
                        # PC'ye geri bildirim gönder
                        uart.write("ESP32: LED Acildi\n") 
                    
                    elif command == "KAPAT":
                        LED.value(0)  # LED'i Söndür
                        # PC'ye geri bildirim gönder
                        uart.write("ESP32: LED Kapatildi\n")
                        
            except Exception as e:
                # Beklenmeyen bir okuma/decode hatası oluşursa yoksay ve döngüye devam et
                print("Veri okuma/çözme hatası:", e)
                
        # İşlemciyi yormamak için kısa bir bekleme süresi ekle
        time.sleep(0.05)

# Doğrudan çalıştırıldığında main() fonksiyonunu çağır
if __name__ == "__main__":
    main()
