import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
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
file_logger = logging.getLogger("WebCrawler")

def run_crawler(target_url=None, file_ext=None, callback=None):
    """
    callback: GUI modunda sonuçları göndermek için fonksiyon
    """
    def log(msg):
        if callback:
            callback(msg)
        else:
            print(msg)
    
    log("\n--- MODÜL D: WEB CRAWLER & DOWNLOADER ---")
    
    if target_url is None:
        target_url = input("Hedef URL (örn: http://the-internet.herokuapp.com/download): ").strip()
    if not target_url.startswith("http"):
        target_url = "https://" + target_url
        
    if file_ext is None:
        file_ext = input("İndirilecek Uzantı (noktasız, örn: pdf, jpg): ").strip().lower()
    if not file_ext.startswith("."):
        file_ext = "." + file_ext

    file_logger.info(f"Crawler başlatıldı: {target_url} (uzantı: {file_ext})")

    save_dir = "indirilenler"
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

    try:
        log(f"[{target_url}] adresine bağlanılıyor...")
        response = requests.get(target_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            log(f"Hata: Sayfaya erişilemedi. Kod: {response.status_code}")
            file_logger.error(f"Sayfa erişim hatası: {response.status_code}")
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.find_all('a')
        
        found_files = []

        log(f"\nTarama yapılıyor... ({len(links)} link bulundu)")
        file_logger.info(f"Sayfada {len(links)} link tarandı")

        for link in links:
            href = link.get('href')
            if href:
                full_url = urljoin(target_url, href)
                
                if full_url.lower().endswith(file_ext):
                    found_files.append(full_url)

        if not found_files:
            log(f"Bu sayfada '{file_ext}' uzantılı dosya bulunamadı.")
            file_logger.info(f"Dosya bulunamadı: {file_ext}")
            return

        log(f"\n{len(found_files)} adet dosya bulundu. İndiriliyor...")
        file_logger.info(f"{len(found_files)} dosya bulundu, indirme başlıyor")

        for file_url in found_files:
            file_name = os.path.join(save_dir, file_url.split("/")[-1])
            
            try:
                log(f"--> İndiriliyor: {file_name}")
                r = requests.get(file_url, stream=True, headers=headers, timeout=10)
                if r.status_code == 200:
                    with open(file_name, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=1024):
                            f.write(chunk)
                    log("   [BAŞARILI]")
                    file_logger.info(f"İndirildi: {file_name}")
                else:
                    log(f"   [HATA] Sunucu hatası: {r.status_code}")
                    file_logger.error(f"İndirme hatası: {file_name} - {r.status_code}")
            except Exception as e:
                log(f"   [HATA] {e}")
                file_logger.error(f"İndirme hatası: {file_name} - {e}")

    except Exception as e:
        log(f"Kritik Hata: {e}")
        file_logger.error(f"Kritik hata: {e}")

if __name__ == "__main__":
    run_crawler()