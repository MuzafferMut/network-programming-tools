import socket
import time
import threading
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
logger = logging.getLogger("PortScanner")


def tcp_port_tarama(ip, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        baslangic = time.time()
        cevap=s.connect_ex((ip, port))
        bitis = time.time()
        time.sleep(0.1)
        if cevap == 0:
            servis = socket.getservbyport(port, 'tcp')
            print("port bulundu: ",port)
            return 1 ,port, (bitis-baslangic)*1000 , servis
        else: 
            return 0 ,port, (bitis-baslangic)*1000 , ""
    finally:
        s.close()

def port_bulma(ip, port, portlar):
    cevap = tcp_port_tarama(ip, port)
    if cevap[0] == 1:
        portlar.append(cevap)

def portlar_tarama(ip, baslangic_port=1, bitis_port=1024):
    portlar = []
    for port in range(baslangic_port, bitis_port+1):
        t = threading.Thread(target=port_bulma, args=(ip, port, portlar))
        t.daemon = True
        t.start()
        thread_list.append(t)
    for t1 in thread_list:
        t1.join()
    return portlar

thread_list = []

def port_scanner_run(ip=None, port_baslangic=None, port_bitis=None, callback=None):
    """
    callback: GUI modunda sonuçları göndermek için fonksiyon
    """
    if ip is None:
        ip = input("IP adresini girin: ")
        port_baslangic = int(input("Port baslangıcını girin: "))
        port_bitis = int(input("Port bitisini girin: "))
    
    logger.info(f"Port taraması başlatıldı: {ip} ({port_baslangic}-{port_bitis})")
    acik_portlar = portlar_tarama(ip, port_baslangic, port_bitis)
    logger.info(f"Port taraması tamamlandı. Açık port sayısı: {len(acik_portlar)}")
    
    sonuc = "\n" + ip + " için Acik portlar:\n\n"
    for port in acik_portlar:
        sonuc += "Port: " + str(port[1]) + " Servis: " + port[3] + " Gecen Süre: " + str(int(port[2])) + " ms\n"
        logger.info(f"Açık port bulundu: {port[1]} ({port[3]})")
    
    if callback:
        callback(sonuc)
    else:
        print(sonuc)

if __name__ == "__main__":
    port_scanner_run()