import machine
import dht
import time
import sys
import select
from lcd_api import LcdApi
from esp8266_i2c_lcd import I2cLcd

# Pin tanımlamaları
DHT_PIN = 4
SDA_PIN = 21
SCL_PIN = 22
BUZZER_PIN = 5

# Sensör ve Bileşen Kurulumları
dht_sensor = dht.DHT11(machine.Pin(DHT_PIN))
buzzer = machine.Pin(BUZZER_PIN, machine.Pin.OUT)
buzzer.value(0) # Başlangıçta kapalı

# I2C LCD Kurulumu
I2C_ADDR = 0x27
total_rows = 2
total_columns = 16

try:
    i2c = machine.I2C(0, scl=machine.Pin(SCL_PIN), sda=machine.Pin(SDA_PIN), freq=400000)
    lcd = I2cLcd(i2c, I2C_ADDR, total_rows, total_columns)
    lcd.putstr("Sistem Hazir...")
    lcd_available = True
except Exception as e:
    print("LCD baslatilamadi:", e)
    lcd_available = False

time.sleep(1)
if lcd_available:
    lcd.clear()

# Seri porttan (REPL) veri okumak için poll nesnesi oluştur
poll_obj = select.poll()
poll_obj.register(sys.stdin, select.POLLIN)

last_read_time = time.ticks_ms()

while True:
    try:
        # 1. Bilgisayardan gelen komutları dinle (Non-blocking)
        poll_results = poll_obj.poll(0)
        if poll_results:
            command = sys.stdin.readline().strip()
            if command == "ALARM":
                buzzer.value(1)
                if lcd_available:
                    lcd.clear()
                    lcd.putstr("! UYARI YUKSEK !")
            elif command == "NORMAL":
                buzzer.value(0)
                if lcd_available:
                    lcd.clear()
                    lcd.putstr("Durum Normal")

        # 2. Her 2 saniyede bir DHT11'i oku ve PC'ye gönder
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, last_read_time) >= 2000:
            last_read_time = current_time
            
            try:
                dht_sensor.measure()
                temp = dht_sensor.temperature()
                hum = dht_sensor.humidity()
                
                # PC'ye gönder (T:25.0,H:60.0 formatında)
                print(f"T:{temp:.1f},H:{hum:.1f}")
                
                # Sadece alarm yoksa ekrana değerleri yaz
                if buzzer.value() == 0 and lcd_available:
                    lcd.clear()
                    lcd.putstr(f"Sicaklik: {temp} C\n")
                    lcd.putstr(f"Nem: {hum} %")
                    
            except OSError as e:
                print("DHT11 okuma hatasi!")
                pass # Sensör okunamadıysa geç
                
    except Exception as e:
        print("Beklenmeyen hata:", e)
    
    time.sleep_ms(100) # CPU'yu rahatlatmak için ufak bir bekleme
