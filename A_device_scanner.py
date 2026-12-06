import socket
import threading
from scapy.all import *
import requests
import logging
import os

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
logger = logging.getLogger("DeviceScanner")

# API ile marka bulma fonksiyonu yapay zekadan yardım alarak yapılmıştır.
def api_ile_marka_bul(mac):
    url = f"https://api.macvendors.com/{mac}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text
        else:
            return "Bilinmiyor"
    except:
        return "Hata"

def ip_sorgu(ip, sepet):
    paket= Ether(dst="ff:ff:ff:ff:ff:ff")/ARP(pdst=ip)
    cevap= srp1(paket, timeout=1, verbose=0)
    if cevap:
        sepet.append((1, ip, socket.gethostbyaddr(ip)[0] ,cevap.hwsrc))

def ip_listesi_olustur(girdi):
    hedef_ipler = []
    if "-" in girdi:
        try:
            kok, aralik = girdi.rsplit('.', 1)
            bas, son = aralik.split('-')
            for i in range(int(bas), int(son) + 1):
                hedef_ipler.append(f"{kok}.{i}")
        except:
            print("Hatalı format! Örn: 192.168.1.10-50")

    elif girdi.count('.') == 3 and girdi.endswith('.'):
         for i in range(1, 255):
            hedef_ipler.append(f"{girdi}{i}")

    elif girdi.count('.') == 2:
        for i in range(1, 255):
            hedef_ipler.append(f"{girdi}.{i}")
            
    else:
        hedef_ipler.append(girdi)
        
    return hedef_ipler

def device_scanner_run(input_ip=None, callback=None):
    """
    callback: GUI modunda sonuçları göndermek için fonksiyon
    """
    if input_ip is None:
        input_ip = input("IP adresini girin: ")
    
    logger.info(f"Tarama başlatıldı: {input_ip}")
    ipler = ip_listesi_olustur(input_ip)
    logger.info(f"Taranacak IP sayısı: {len(ipler)}")

    thread_listesi = []
    aktif_ipler = []
    for ip in ipler:
        thread = threading.Thread(target=ip_sorgu, args=(ip,aktif_ipler))
        thread.daemon = True
        thread.start()
        thread_listesi.append(thread)

    for t in thread_listesi:
        t.join()

    logger.info(f"Tarama tamamlandı. Bulunan cihaz sayısı: {len(aktif_ipler)}")
    
    sonuc = "\nAktif IP Adresleri:\n"
    for ip in aktif_ipler:
        marka = api_ile_marka_bul(ip[3])
        sonuc += f"IP: {ip[1]}, Hostname: {ip[2]}, MAC: {ip[3]}, Marka: {marka}\n"
        logger.info(f"Cihaz bulundu: {ip[1]} - {ip[3]} ({marka})")
    
    if callback:
        callback(sonuc)
    else:
        print(sonuc)

if __name__ == "__main__":
    device_scanner_run()








