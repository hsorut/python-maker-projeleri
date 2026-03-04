import cv2
import numpy as np
import time
import os
import logging
import pygame
import pyttsx3
import threading

# ----------------- AYARLAR -----------------
KAMERA_INDEKSI = 0
MODEL_DOSYASI = 'detect.tflite'
ETIKET_DOSYASI = 'labelmap.txt'
MIN_GIVEN_SKORU = 0.60
UYARI_ARALIGI_SN = 10
ALGILANACAK_NESNELER = ['person']
LOG_DOSYASI = 'sistem_log.txt'
YEDEK_SES_KLASORU = 'yedek_sesler'
# -------------------------------------------

# loglama yapılandırması - Hem dosyaya hem terminale
logger = logging.getLogger('NesneTanima')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')

file_handler = logging.FileHandler(LOG_DOSYASI)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)


try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    logger.critical("HATA: TFLite Runtime kütüphanesi bulunamadı.")
    logger.critical("Lütfen kurulum adımlarını takip edin.")
    exit(1)

tts_engine = None
try:
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 150) # Konuşma hızı
except Exception as e:
    logger.warning(f"pyttsx3 başlatılamadı, alternatif pygame denenecek. Hata: {e}")

# Yedek mp3'lerin bulunacağı klasörü oluştur
if not os.path.exists(YEDEK_SES_KLASORU):
    os.makedirs(YEDEK_SES_KLASORU)

def setup_model():
    try:
        with open(ETIKET_DOSYASI, 'r') as f:
            labels = [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        logger.error(f"'{ETIKET_DOSYASI}' bulunamadı.")
        return None, None, None, None

    try:
        interpreter = Interpreter(model_path=MODEL_DOSYASI)
        interpreter.allocate_tensors()
    except ValueError:
        logger.error(f"'{MODEL_DOSYASI}' yüklenemedi. Lütfen modelin klasörde olduğundan emin olun.")
        return None, None, None, None

    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    _, height, width, _ = input_details[0]['shape']

    logger.info(f"Model yüklendi. Giriş boyutu: {width}x{height}")
    return interpreter, input_details, output_details, labels, (width, height)

def setup_audio():
    try:
        pygame.mixer.init()
        logger.info("Ses sistemi (pygame) yedek oynatıcı olarak başlatıldı.")
    except Exception as e:
        logger.error(f"Ses sistemi başlatılamadı. Hata: {e}")

def ses_cal_pyttsx3(metin):
    """pyttsx3 kullanarak çevrimdışı sesli okuma yapan thread fonksiyonu"""
    try:
        if tts_engine:
            tts_engine.say(f"{metin} algılandı")
            tts_engine.runAndWait()
    except Exception as e:
        logger.error(f"pyttsx3 ses çalma hatası: {e}")

def sesli_uyari_ver(metin):
    # 1. Öncelik: pyttsx3 ile çevrimdışı konuşturma (Thread ile ana akışı bloklamadan)
    if tts_engine:
        logger.info(f"Sesli uyarı (pyttsx3) tetiklendi: {metin}")
        t = threading.Thread(target=ses_cal_pyttsx3, args=(metin,))
        t.daemon = True
        t.start()
        return

    # 2. Öncelik (Fallback): Eğer pyttsx3 yoksa yedek klasördeki mp3'ü pygame ile çal
    yedek_dosya = os.path.join(YEDEK_SES_KLASORU, f"uyari_{metin.lower().replace(' ', '_')}.mp3")
    
    if os.path.exists(yedek_dosya):
        try:
            if pygame.mixer.get_init():
                if not pygame.mixer.music.get_busy():
                    logger.info(f"Yedek ses dosyası çalınıyor: {yedek_dosya}")
                    pygame.mixer.music.load(yedek_dosya)
                    pygame.mixer.music.play()
            else:
                logger.warning(f"Pygame hazır değil, '{yedek_dosya}' çalınamadı.")
        except Exception as e:
            logger.error(f"Pygame yedek ses çalma hatası: {e}")
    else:
        logger.warning(f"Sistemde pyttsx3 çalışmıyor ve yedek dosya ({yedek_dosya}) bulunamadı. Sadece log düştü.")

def kameraya_baglan():
    while True:
        kamera = cv2.VideoCapture(KAMERA_INDEKSI)
        if kamera.isOpened():
            logger.info(f"Kamera ({KAMERA_INDEKSI}) başarıyla başlatıldı.")
            return kamera
        
        logger.error(f"Kamera ({KAMERA_INDEKSI}) başlatılamadı. 5 saniye sonra tekrar denenecek...")
        kamera.release()
        time.sleep(5)

def main():
    logger.info("--- Sistem Başlatılıyor ---")
    interpreter, in_details, out_details, labels, model_size = setup_model()
    if interpreter is None:
        logger.critical("Model yüklenemediği için sistem durduruluyor.")
        return

    setup_audio()
    kamera = kameraya_baglan()
    logger.info("Nesne tanıma döngüsü başlıyor... (Arka planda çalışıyor)")

    son_uyari_zamanlari = {}

    try:
        while True:
            basari, kare = kamera.read()
            if not basari:
                logger.error("Kameradan kare okunamadı! (Kablo kopukluğu veya güç sorunu). Yeniden bağlanılıyor...")
                kamera.release()
                time.sleep(5)
                kamera = kameraya_baglan()
                continue

            # Görüntü işleme - TFLite
            kare_rgb = cv2.cvtColor(kare, cv2.COLOR_BGR2RGB)
            kare_resized = cv2.resize(kare_rgb, model_size)
            input_data = np.expand_dims(kare_resized, axis=0)

            interpreter.set_tensor(in_details[0]['index'], input_data)
            interpreter.invoke()

            classes = interpreter.get_tensor(out_details[1]['index'])[0]
            scores = interpreter.get_tensor(out_details[2]['index'])[0]

            su_anki_zaman = time.time()

            for i in range(len(scores)):
                if scores[i] > MIN_GIVEN_SKORU:
                    class_id = int(classes[i])

                    if class_id < len(labels):
                        label = labels[class_id]
                    else:
                        continue

                    if label in ALGILANACAK_NESNELER:
                        son_uyari = son_uyari_zamanlari.get(label, 0)
                        if (su_anki_zaman - son_uyari) > UYARI_ARALIGI_SN:
                            logger.info(f"*** NESNE ALGILANDI: {label} (Skor: {scores[i]:.2f}) ***")
                            sesli_uyari_ver(label)
                            son_uyari_zamanlari[label] = su_anki_zaman

            # cv2.imshow() KASTEN KALDIRILDI - ENDÜSTRİYEL / HEADLESS ÇALIŞMA İÇİN

            # Küçük bir gecikme ekleyerek CPU'yu %100 meşgul etmesini engelleyebiliriz (opsiyonel)
            # time.sleep(0.1)

    except KeyboardInterrupt:
        logger.info("Program kullanıcı (SIGINT) tarafından sonlandırıldı.")
    except Exception as e:
        logger.critical(f"Beklenmeyen bir sistem hatası oluştu: {e}", exc_info=True)
    finally:
        logger.info("Temizlik yapılıyor... Kamera kapatılıyor.")
        if kamera:
            kamera.release()
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        logger.info("--- Sistem Kapandı ---")

if __name__ == "__main__":
    main()