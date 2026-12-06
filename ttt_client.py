import socket
import threading
import json
import time
import logging
import os

# TTT Client için özel logger (sadece B/client_logs.txt'ye yazar)
LOG_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(LOG_DIR, "ttt_client_logs.txt")

# Kendi logger'ımızı oluştur (root logger'ı kullanma)
logger = logging.getLogger("TicTacToeClient")
logger.setLevel(logging.INFO)
logger.handlers.clear()  # Önceki handler'ları temizle

# Sadece dosyaya yaz
file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
logger.addHandler(file_handler)
logger.propagate = False  # Root logger'a iletme

oyun_durumu = {
    "tahta": [" "] * 9,
    "benim_sembolum": None, # X veya O
    "sira_kimde": None,     # 0 veya 1
    "aktif": True,
    "room_id": None,
    "baglanti_kopar": False # Thread'i durdurmak için bayrak
}

def tahtayi_yazdir():
    b = oyun_durumu["tahta"]
    print("\n")
    print(f" {b[0]} | {b[1]} | {b[2]} ")
    print("-----------")
    print(f" {b[3]} | {b[4]} | {b[5]} ")
    print("-----------")
    print(f" {b[6]} | {b[7]} | {b[8]} ")
    print("\n")

def run_server_data(mesaj):
    tip = mesaj.get("type")
    data = mesaj.get("data", {})

    if tip == "WELCOME":
        print("[+] Sunucuya başarıyla bağlanıldı. Hoş geldin!")
        logger.info("Client: Sunucuya bağlandı.")
        
    elif tip == "CREATE_SUCCESS":
        oyun_durumu["room_id"] = data["room_id"]
        print(f"[+] Oda oluşturuldu! Oda ID: {data['room_id']}")
        logger.info(f"Client: Oda {data['room_id']} oluşturuldu.")
        print("[-] Rakip oyuncu bekleniyor...")

    elif tip == "JOIN_SUCCESS":
        oyun_durumu["room_id"] = data["room_id"]
        print(f"[+] {data['room_id']} numaralı odaya başarıyla katıldın!")
        logger.info(f"Client: Oda {data['room_id']}'ye katıldı.")
        print("[-] Oyunun başlaması bekleniyor...")

    elif tip == "START":
        oyun_durumu["benim_sembolum"] = data["hamle"]
        # X her zaman 0 (ilk oyuncu), O her zaman 1 (ikinci oyuncu) olarak başlar
        oyun_durumu["sira_kimde"] = 0 
        
        print(f"\n[!] OYUN BAŞLADI!")
        print(f"[!] Rakibiniz: {data['rival_name']}")
        print(f"[!] Sizin Sembolünüz: {data['hamle']}")
        logger.info(f"Client: Oyun başladı. Sembol: {data['hamle']}, Rakip: {data['rival_name']}")
        tahtayi_yazdir()
        
        if oyun_durumu["benim_sembolum"] == "X":
            print(">>> SIRA SİZDE! Hamle yapmak için 1-9 arası bir sayı girin.")
        else:
            print(">>> SIRA RAKİPTE. Bekleniyor...")

    elif tip == "STATE":
        oyun_durumu["tahta"] = data["board"]
        oyun_durumu["sira_kimde"] = data["turn"]
        
        # Detaylı tahta logu
        logger.info(f"Client: Tahta güncellendi: {data['board']}")
        
        tahtayi_yazdir()
        
        siradaki_sembol = "X" if data["turn"] == 0 else "O"
        
        if siradaki_sembol == oyun_durumu["benim_sembolum"]:
            print(">>> SIRA SİZDE! Hamlenizi yapın (1-9):")
            logger.info("Client: Sıra bende")
        else:
            print(f">>> Sıra rakipte ({siradaki_sembol}). Bekleniyor...")
            logger.info(f"Client: Sıra rakipte ({siradaki_sembol})")

    elif tip == "RESULT":
        sonuc = data["result"]
        oyun_durumu["aktif"] = False
        oyun_durumu["baglanti_kopar"] = True
        
        if "board" in data:
            oyun_durumu["tahta"] = data["board"]
        tahtayi_yazdir()
        
        if sonuc == "X_WIN":
            if oyun_durumu["benim_sembolum"] == "X":
                print("\n[SONUÇ] KAZANDINIZ! Tebrikler (X).")
                logger.info("Client: Oyun bitti - KAZANDI (X)")
            else:
                print("\n[SONUÇ] KAYBETTİNİZ. İyi oyundu.")
                logger.info("Client: Oyun bitti - KAYBETTİ (X kazandı)")
            
        elif sonuc == "O_WIN":
            if oyun_durumu["benim_sembolum"] == "O":
                print("\n[SONUÇ] KAZANDINIZ! Tebrikler (O).")
                logger.info("Client: Oyun bitti - KAZANDI (O)")
            else:
                print("\n[SONUÇ] KAYBETTİNİZ. İyi oyundu.")
                logger.info("Client: Oyun bitti - KAYBETTİ (O kazandı)")
            
        elif sonuc == "DRAW":
             print("\n[SONUÇ] OYUN BERABERE BİTTİ!")
             logger.info("Client: Oyun bitti - BERABERE")
             
        elif sonuc == "LEAVE_ENEMY":
            print("\n[!] Rakip oyundan ayrıldı. Hükmen GALİPSİNİZ!")
            logger.info("Client: Rakip ayrıldı - Hükmen galip")
            
        elif sonuc == "LEAVE":
            print("\n[-] Oyundan ayrıldınız.")
            logger.info("Client: Oyundan ayrıldı")

    elif tip == "ERROR":
        print(f"\n[HATA] Sunucudan mesaj: {data.get('message', 'Bilinmeyen hata')}")
        logger.error(f"Client: Sunucu hatası - {data.get('message', 'Bilinmeyen hata')}")

    else:
        print(f"[?] Bilinmeyen mesaj tipi alındı: {tip}")


def listen_server_data(server):

    reader = server.makefile('r', encoding='utf-8')
    while not oyun_durumu["baglanti_kopar"]:
        try:
            data_line = reader.readline()
            if not data_line:
                print("[-] Sunucu bağlantısı kesildi.")
                oyun_durumu["aktif"] = False
                oyun_durumu["baglanti_kopar"] = True
                break
        
            data = json.loads(data_line)
            run_server_data(data)
        except Exception as e:
            if not oyun_durumu["baglanti_kopar"]:
                 print(f"Hata listen_server_data: {e}")
            break
    try:
        reader.close()
    except:
        pass

def client_run(ip=None, port=None, isim=None):
    """
    ip, port, isim: GUI'den geçilebilir, None ise konsoldan alınır
    """
    if ip is None:
        ip = input("Sunucu IP adresini girin (Varsayılan: 127.0.0.1): ") or "127.0.0.1"
    if port is None:
        port = int(input("Sunucu portunu girin: "))
    
    print(f"Sunucu IP adresi: {ip}")
    print(f"Sunucu portu: {port}")
    
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.connect((ip, port))
    except Exception as e:
        print(f"[!] Bağlantı hatası: {e}")
        return

    listener = threading.Thread(target=listen_server_data, args=(server,))
    listener.daemon = True
    listener.start()

    if isim is None:
        isim = input("Adınız: ").strip()
    if not isim:
        print("İsim boş olamaz.")
        server.close()
        return
    ilk_mesaj = {"version": "1.0", "type": "HELLO", "data": {"name": isim}}
    server.send((json.dumps(ilk_mesaj) + "\n").encode())
    
    time.sleep(0.5) 
    print("\n--- MENÜ ---")
    print("1. Yeni Oda Oluştur")
    print("2. Odaya Katıl")
    secim = input("Seçiminiz (1/2): ")
    
    if secim == "1":
        req = {"version": "1.0", "type": "CREATE"}
        server.send((json.dumps(req) + "\n").encode())
    elif secim == "2":
        oda_id = input("Katılmak istediğiniz Oda ID: ")
        req = {"version": "1.0", "type": "JOIN", "data": {"room_id": oda_id}}
        server.send((json.dumps(req) + "\n").encode())
    else:
        print("Geçersiz seçim.")
        oyun_durumu["baglanti_kopar"] = True
        server.close()
        return

    timeout_counter = 0
    while oyun_durumu["room_id"] is None and oyun_durumu["aktif"]:
        time.sleep(0.1)
        timeout_counter += 1
        if timeout_counter > 50:
            print("[HATA] Sunucudan cevap alınamadı (timeout).")
            oyun_durumu["baglanti_kopar"] = True
            server.close()
            return
    
    if not oyun_durumu["aktif"]:
        return
    
    print("[-] Oyun moduna geçiliyor...")
    
    while oyun_durumu["aktif"]:
        try:
            if oyun_durumu["baglanti_kopar"]:
                break
            
            enter = input("=> ")
            
            if not oyun_durumu["aktif"]:
                break
                
            if enter.lower() == "leave":
                server.send((json.dumps({"version": "1.0", "type": "LEAVE"}) + "\n").encode())
                break 
                
            if enter.isdigit() and 1 <= int(enter) <= 9:
                if oyun_durumu["sira_kimde"] is None:
                    print("Oyun henüz başlamadı.")
                elif (oyun_durumu["sira_kimde"] == 0 and oyun_durumu["benim_sembolum"] == "X") or \
                   (oyun_durumu["sira_kimde"] == 1 and oyun_durumu["benim_sembolum"] == "O"):
                    logger.info(f"Client: Hamle gönderildi -> Hücre {enter}")
                    server.send((json.dumps({"version": "1.0", "type": "MOVE", "data": {"hamle": int(enter)}}) + "\n").encode())
                else:
                    print("Sıra sizde değil.")
            else:
                 print("Geçersiz giriş! Hamle (1-9) veya 'leave'.")

        except Exception as e:
            print(f"Hata main loop: {e}")
            break

    oyun_durumu["baglanti_kopar"] = True
    server.close()
    listener.join(timeout=2)
    print("Client kapatıldı.")

if __name__ == "__main__":
    client_run()