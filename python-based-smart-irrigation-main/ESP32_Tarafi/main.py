from machine import Pin, ADC, UART
import time

# --- PİN TANIMLAMALARI ---
# Toprak Nemi Sensörü (Analog Okuma - Örn: Pin 32)
nem_sensoru = ADC(Pin(32))
# ESP32'nin ADC çözünürlüğü normalde 12-bit'tir (0-4095)
# Voltaj aralığını 0-3.3V olarak ayarlıyoruz
nem_sensoru.atten(ADC.ATTN_11DB) 

# Su Pompası Rölesi (Dijital Çıkış - Örn: Pin 5)
role_pin = Pin(5, Pin.OUT)
# Röle modülünüz Active-LOW (Düşükte tetiklenen) ise başlangıçta röleyi KAPALI (HIGH) tutun.
# Eğer Active-HIGH ise value(0) yapın. Bu projede yaygın olan Active-LOW varsayılmıştır.
role_pin.value(1) 

# --- UART (SERİ HABERLEŞME) AYARLARI ---
# USB üzerinden bilgisayar (Thonny/Python) ile haberleşmek için UART0 kullanılır.
# Baudrate Python tarafıyla aynı olmalıdır (115200 önerilir).
uart = UART(0, 115200)
# UART için rx ve tx bufferlarını ayarlamak stabiliteyi artırabilir
uart.init(115200, bits=8, parity=None, stop=1)

# Zamanlayıcı (non-blocking bekleme için)
son_okuma_zamani = 0
okuma_araligi = 2000  # Her 2 saniyede bir okuma yap (milisaniye)

print("ESP32 Akıllı Tarım Sistemi Başlatıldı.")

def role_ac():
    """Röleyi açar (Pompayı çalıştırır). Active-LOW için 0 yapılır."""
    role_pin.value(0)
    print("LOG: Pompa CALISIYOR.")

def role_kapat():
    """Röleyi kapatır (Pompayı durdurur). Active-LOW için 1 yapılır."""
    role_pin.value(1)
    print("LOG: Pompa DURDURULDU.")

while True:
    su_anki_zaman = time.ticks_ms()
    
    # 1. BELİRLİ ARALIKLARLA NEM OKUYUP PC'YE GÖNDERME
    if time.ticks_diff(su_anki_zaman, son_okuma_zamani) >= okuma_araligi:
        nem_degeri = nem_sensoru.read()
        
        # PC tarafındaki Python kodunun beklediği formatta "NEM:DEGER" gönder
        mesaj = "NEM:{}\n".format(nem_degeri)
        uart.write(mesaj.encode('utf-8'))
        
        # Thonny ekranında (REPL) görmek isterseniz diye (İsteğe bağlı)
        print("Gonderilen: NEM:", nem_degeri)
        
        son_okuma_zamani = su_anki_zaman

    # 2. UART ÜZERİNDEN GELEN KOMUTLARI DİNLEME
    if uart.any():
        try:
            # Gelen veriyi oku ve stringe çevir, gereksiz boşlukları/satır sonlarını temizle
            gelen_veri = uart.readline().decode('utf-8').strip()
            
            if gelen_veri == "SULA":
                print("PC_KOMUT: SULAMA BASLATILDI")
                role_ac()
                
            elif gelen_veri == "DUR":
                print("PC_KOMUT: SULAMA DURDURULDU")
                role_kapat()
                
        except Exception as e:
            # Okuma veya decode etme sırasında oluşabilecek hataları yakala
            print("UART Okuma Hatası:", e)
    
    # Döngünün çok hızlı çalışıp işlemciyi yormaması için küçük bir gecikme
    time.sleep_ms(10)
