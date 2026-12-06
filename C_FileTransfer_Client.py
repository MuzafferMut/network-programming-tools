import socket
import os
import threading
import json
import logging

# Logging yapılandırması
LOG_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(LOG_DIR, "logs.txt")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
ft_client_logger = logging.getLogger("FTClient")

BUFFER = 1024

def benzersiz_isim_yap(klasor_yolu, dosya_adi):
    tam_yol = os.path.join(klasor_yolu, dosya_adi)
    if not os.path.exists(tam_yol):
        return dosya_adi
    isim, uzanti = os.path.splitext(dosya_adi)
    sayac = 1
    while True:
        yeni_ad = f"{isim}_{sayac}{uzanti}"
        yeni_yol = os.path.join(klasor_yolu, yeni_ad)
        if not os.path.exists(yeni_yol):
            return yeni_ad
        sayac += 1

def dosyaları_listeleme_istegi(ip, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((ip, port))
        header= {"veri_turu": "dosyaları_listeleme_istegi"}
        header_json= json.dumps(header)
        s.send(header_json.encode("utf-8"))
        cevap_coded = s.recv(BUFFER)
        cevap_json = cevap_coded.decode("utf-8")
        cevap = json.loads(cevap_json)
        if cevap["veri_turu"] == "dosyaları_listeleme_istegi_onay":
            print("Dosyaları listeleme isteği onaylandı!")
            ft_client_logger.info(f"Dosya listesi alındı: {ip}:{port}")
            cevap_dosyalar = cevap["dosyalar"]
            if cevap_dosyalar:
                print("-" * 45)
                print(f" {'NO':<8} {'DOSYA ADI':<35}")
                print("-" * 45)
                for i, dosya in enumerate(cevap_dosyalar, 1):
                    sira_no = f"{i}."
                    print(f" {sira_no:<8} {dosya:<35}")
                print("-" * 45)
            else:
                print("Klasör boş!")
        elif cevap["veri_turu"] == "dosyaları_listeleme_istegi_red":
            print("Dosyaları listeleme isteği reddedildi!") 
        else:
            print("Bilinmeyen bir cevap alındı!")
    except Exception as e:
        print("Hata oluştu: ", e)
        ft_client_logger.error(f"Dosya listeleme hatası: {e}")
    finally:
        s.close()

def dosya_gonderme_istegi(ip, port, dosya_yolu):
    if not os.path.exists(dosya_yolu):
        print("Dosya bulunamadi!")
        return
    
    dosya_adi = os.path.basename(dosya_yolu)
    dosya_boyutu = os.path.getsize(dosya_yolu)
    
    header_json = json.dumps({"veri_turu": "dosya_gonderme_istegi", "dosya_adi": dosya_adi, "dosya_boyutu": dosya_boyutu})
    header = header_json.encode("utf-8")
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((ip, port))
    s.send(header)
    
    cevap_json = s.recv(BUFFER)
    cevap = json.loads(cevap_json.decode("utf-8"))

    if cevap["veri_turu"] == "dosya_gonderme_istegi_red":
        print("Dosya gönderme isteğin sunucu tarafından reddedildi!")
        return
    elif cevap["veri_turu"] == "dosya_gonderme_istegi_onay":
        print("Dosya gönderme isteğin sunucu tarafından onaylandı! Gönderim başlıyor...")
        with open(dosya_yolu, "rb") as dosya:
            ilerleme = 0
            while True:
                veri = dosya.read(BUFFER)
                if not veri:
                    break
                ilerleme += len(veri)
                s.send(veri)
                print("Dosya gönderimi ilerleyiyor...", ilerleme/dosya_boyutu*100, "%")
        print("Dosya gönderimi tamamlandı: ", dosya_adi)
        ft_client_logger.info(f"Dosya gönderildi: {dosya_adi} -> {ip}:{port}")
    else:
        print("Bilinmeyen bir cevap alındı! Gönderim başarısız!")
        return
    
    s.close()

def dosya_alma_istegi(ip, port, dosya_adi, dosya_yolu):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((ip, port))
        header = {"veri_turu": "dosya_alma_istegi", "dosya_yolu": dosya_yolu, "dosya_adi": dosya_adi}
        header_json = json.dumps(header)
        s.send(header_json.encode("utf-8"))

        cevap = json.loads(s.recv(BUFFER).decode("utf-8"))
        if cevap["veri_turu"] == "dosya_alma_istegi_onay":
            dosya_boyutu = cevap["dosya_boyutu"]
            print("Dosya alma isteği onaylandı! Dosya Boyutu: ", dosya_boyutu/1024/1024, "MB")
            header = {"veri_turu": "dosya_alma_istegi_hazir"}
            header_json = json.dumps(header)
            s.send(header_json.encode("utf-8"))
            guvenli_dosya_adi = benzersiz_isim_yap(dosya_yolu, dosya_adi)
            kayit_yolu = os.path.join(dosya_yolu, guvenli_dosya_adi)
            with open(kayit_yolu, "wb") as dosya:
                ilerleme = 0
                while True:
                    veri = s.recv(BUFFER)
                    if not veri:
                        break
                    ilerleme += len(veri)
                    dosya.write(veri)
                    if ilerleme/dosya_boyutu*100 % 20 == 0:
                        print("Dosya alma ilerleyiyor...", ilerleme/dosya_boyutu*100, "%")
            print("Dosya alma tamamlandı: ", dosya_adi)
            
        elif cevap["veri_turu"] == "dosya_alma_istegi_red":
            print("Dosya alma isteği sunucu tarafından reddedildi!")
        elif cevap["veri_turu"] == "dosya_alma_istegi_red_bulunamadi":
            print("Dosya alma isteği reddedildi! Belirtilen dosya bulunamadı!")
        else:
            print("Bilinmeyen bir cevap alındı! Alma isteği başarısız!")
    except Exception as e:
        print("Hata oluştu: ", e)
    finally:
        s.close()
    
    
def file_transfer_client_run():
    ip = input("Sunucu ip adresini giriniz: ")
    port = int(input("Sunucu portunu giriniz: "))
    while True:
        request = input("Dosyaları listeleme isteği için '1'\n dosya gönderme isteği için '2'\n dosya alma isteği için '3'\n başka bir sunucuya geçiş için '4'\n çıkış için '0'\n istek: ")
        if request == "1":
            dosyaları_listeleme_istegi(ip, port)
        elif request == "2":
            dosya_yolu = input("Dosya yolu (Örn: C:\\path\\to\\test.txt): ")
            dosya_gonderme_istegi(ip, port, dosya_yolu)
        elif request == "3":
            dosya_adi = input("Dosya adi: ")
            dosya_yolu = input("Kaydedilecek klasör yolu (Örn: C:\\path\\to\\downloads): ")
            dosya_alma_istegi(ip, port, dosya_adi, dosya_yolu)
        elif request == "4":
            ip = input("Sunucu ip adresini giriniz: ")
            port = int(input("Sunucu portunu giriniz: "))
        elif request == "0":
            print("Program sonlandırılıyor...")
            break
        else:
            print("Geçersiz istek!")

if __name__ == "__main__":
    file_transfer_client_run()

