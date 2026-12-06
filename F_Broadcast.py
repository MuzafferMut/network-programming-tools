import socket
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
bc_logger = logging.getLogger("Broadcast")

BROADCAST_IP = '<broadcast>'
BROADCAST_PORT = 50000
BUFFER_SIZE = 1024

# GUI callback için global değişken
_gui_callback = None
_listener_running = False

def set_gui_callback(callback):
    """GUI modunda broadcast mesajlarını göndermek için callback ayarla"""
    global _gui_callback
    _gui_callback = callback

def broadcast_listener():
    """Ağdan gelen broadcast mesajlarını dinler"""
    global _listener_running
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        sock.bind(('', BROADCAST_PORT))
        _listener_running = True
        bc_logger.info(f"Broadcast dinleyici başlatıldı (Port: {BROADCAST_PORT})")
    except Exception as e:
        if _gui_callback:
            _gui_callback(f"[HATA] Broadcast dinleyici başlatılamadı: {e}")
        else:
            print(f"[HATA] Broadcast dinleyici başlatılamadı: {e}")
        bc_logger.error(f"Broadcast dinleyici başlatılamadı: {e}")
        return

    while _listener_running:
        try:
            sock.settimeout(1.0)  # 1 saniye timeout ile kontrol
            data, addr = sock.recvfrom(BUFFER_SIZE)
            if data:
                decoded_message = data.decode('utf-8')
                msg = f"[BROADCAST] {addr[0]}: {decoded_message}"
                bc_logger.info(f"Mesaj alındı: {addr[0]} -> {decoded_message}")
                if _gui_callback:
                    _gui_callback(msg)
                else:
                    print(f"\n{msg}")
        except socket.timeout:
            continue  # Timeout, tekrar dene
        except Exception as e:
            if not _listener_running:
                break
            continue

def stop_listener():
    """Broadcast dinleyiciyi durdurur"""
    global _listener_running
    _listener_running = False
    bc_logger.info("Broadcast dinleyici durduruldu")

def send_broadcast(message=None, callback=None):
    """
    Broadcast mesajı gönderir.
    message: Gönderilecek mesaj (None ise konsoldan alınır)
    callback: GUI modunda durum mesajı için
    """
    def log(msg):
        if callback:
            callback(msg)
        else:
            print(msg)
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    if message is None:
        log("Broadcast Mesaj Gönderimi")
        message = input("Mesajiniz: ")
    
    if message:
        try:
            sock.sendto(message.encode('utf-8'), (BROADCAST_IP, BROADCAST_PORT))
            log("✓ Mesaj tüm ağa gönderildi.")
            bc_logger.info(f"Broadcast gönderildi: {message}")
        except Exception as e:
            log(f"[HATA] Mesaj gönderilemedi: {e}")
            bc_logger.error(f"Broadcast gönderme hatası: {e}")
    
    sock.close()

def start_listener_thread():
    """Broadcast dinleyiciyi arka planda başlatır"""
    listener_thread = threading.Thread(target=broadcast_listener, daemon=True)
    listener_thread.start()
    return listener_thread

if __name__ == "__main__":
    start_listener_thread()
    while True:
        cmd = input("Komut (gonder/cikis): ")
        if cmd == "gonder":
            send_broadcast()
        elif cmd == "cikis":
            stop_listener()
            break