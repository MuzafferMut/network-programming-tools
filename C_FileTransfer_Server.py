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
ft_server_logger = logging.getLogger("FTServer")

PORT = 12345
IP = "0.0.0.0"
DEPO_YOLU = os.path.join(LOG_DIR, "Server Storage")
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

def dosyaları_listele(client, address, DEPO_YOLU):
    try:
        if not os.path.exists(DEPO_YOLU):
            os.makedirs(DEPO_YOLU)
        dosyalar = os.listdir(DEPO_YOLU)
        send = {"veri_turu": "dosyaları_listeleme_istegi_onay", "dosyalar": dosyalar}
        send_json = json.dumps(send)
        client.send(send_json.encode("utf-8"))
        print("Dosya listesi ", address, "ip adresine gönderildi!")
        ft_server_logger.info(f"Dosya listesi gönderildi: {address}")
    except Exception as e:
        print("Dosya listesi gönderilemedi! Hata: ", e)
    finally:
        client.close()

def dosya_al(client, address, DEPO_YOLU, dosya_adi, dosya_boyutu):
    try:
        onay = {"veri_turu": "dosya_gonderme_istegi_onay"}
        onay_json = json.dumps(onay)
        client.send(onay_json.encode("utf-8"))
        print("Dosya alma isteği onaylandı. Dosya alımı başlıyor... ")
        if not os.path.exists(DEPO_YOLU):
            os.makedirs(DEPO_YOLU)
        güvenli_dosya_adi = benzersiz_isim_yap(DEPO_YOLU, dosya_adi)
        dosya_yolu = os.path.join(DEPO_YOLU, güvenli_dosya_adi)
        with open(dosya_yolu, "wb") as dosya:
            ilerleme = 0
            while True:
                veri = client.recv(BUFFER)
                if not veri:
                    break
                dosya.write(veri)
                ilerleme += len(veri)
                print("Dosya alimi ilerleyiyor...", ilerleme/dosya_boyutu*100, "%")
        print("Dosya alimi tamamlandi: ", dosya_adi)
        ft_server_logger.info(f"Dosya alındı: {dosya_adi} <- {address}")
    except Exception as e:
        print("Dosya alınamadı! Hata: ", e)
    finally:
        client.close()

def dosya_gonder(client, address, DEPO_YOLU, dosya_adi):
    try:
        dosya_yolu = os.path.join(DEPO_YOLU, dosya_adi)
        if not os.path.exists(dosya_yolu):
            client.send(json.dumps({"veri_turu": "dosya_alma_istegi_red_bulunamadi"}).encode("utf-8"))
            print(address, " ip adresi tarafından belirtilen dosya bulunamadı. İstek reddedildi!")
            return
        
        dosya_boyutu = os.path.getsize(dosya_yolu)
        client.send(json.dumps({"veri_turu": "dosya_alma_istegi_onay", "dosya_boyutu": dosya_boyutu}).encode("utf-8"))
        print("Dosya gönderme isteği onaylandı. Dosya gönderimi başlıyor... ", address, " " , dosya_adi)
        cevap = json.loads(client.recv(BUFFER).decode("utf-8"))
        if cevap["veri_turu"] == "dosya_alma_istegi_hazir":
            ilerleme = 0
            with open(dosya_yolu, "rb") as dosya:
                while True:
                    veri = dosya.read(BUFFER)
                    if not veri:
                        break
                    ilerleme += len(veri)
                    client.send(veri)
                    if ilerleme/dosya_boyutu*100 % 20 == 0:
                        print("Dosya gönderimi ilerleyiyor...", ilerleme/dosya_boyutu*100, "%")
        print("Dosya gönderimi tamamlandı: ", dosya_adi)
    except Exception as e:
        print("Dosya gönderilemedi! Hata: ", e)
    finally:
        client.close()

def file_transfer_server_run():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((IP, PORT))
    server.listen(5)
    print("Sunucu başlatıldı!")
    ft_server_logger.info(f"FT Server başlatıldı: {IP}:{PORT}")
    threads = []
    while True:
        client, address = server.accept()
        print("Bağlantı kuruldu! Bağlanan ip: ", address)
        ft_server_logger.info(f"Client bağlandı: {address}")
        header_coded = client.recv(BUFFER)
        header_json = header_coded.decode("utf-8")
        header = json.loads(header_json)
        if header["veri_turu"] == "dosyaları_listeleme_istegi":
            thread = threading.Thread(target=dosyaları_listele, args=(client, address, DEPO_YOLU))
            thread.daemon = True
            thread.start()
            threads.append(thread)
        elif header["veri_turu"] == "dosya_gonderme_istegi":
            thread = threading.Thread(target=dosya_al, args=(client, address, DEPO_YOLU, header["dosya_adi"], header["dosya_boyutu"]))
            thread.daemon = True
            thread.start()
            threads.append(thread)
        elif header["veri_turu"] == "dosya_alma_istegi":
            thread = threading.Thread(target=dosya_gonder, args=(client, address, DEPO_YOLU, header["dosya_adi"]))
            thread.daemon = True
            thread.start()
            threads.append(thread)
        else:
            print("Bilinmeyen bir istek alındı!")

    print("Sunucu kapatılıyor...")
    for thread in threads:
        thread.join()

if __name__ == "__main__":
    file_transfer_server_run()




        