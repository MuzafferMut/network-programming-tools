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
logger = logging.getLogger("Wikipedia")

def wikipedia_run(topic=None, callback=None):
    """
    callback: GUI modunda sonuçları göndermek için fonksiyon
    """
    def log(msg):
        if callback:
            callback(msg)
        else:
            print(msg)
    
    log("\n--- MODÜL E: WIKIPEDIA VERİ ÇEKİCİ (TÜRKÇE) ---")
    
    if topic is None:
        topic = input("Aranacak Konu: ").strip().replace(" ", "_")
    else:
        topic = topic.strip().replace(" ", "_")
    
    logger.info(f"Wikipedia araması başlatıldı: {topic}")
    
    api_url = f"https://tr.wikipedia.org/api/rest_v1/page/summary/{topic}"
    
    headers = {
        'User-Agent': 'NetworkProgrammingProject/1.0 (ogrenci@mail.com)'
    }
    
    try:
        response = requests.get(api_url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            title = data.get("title", "Bilinmiyor")
            extract = data.get("extract", "Özet bulunamadı.")
            log(f"\n--- {title} ---")
            log(extract)
            logger.info(f"Wikipedia sonucu bulundu: {title}")
        elif response.status_code == 403:
            log("HATA: 403 Forbidden. User-Agent başlığı kabul edilmedi.")
            logger.error("Wikipedia erişim engellendi: 403 Forbidden")
        else:
            log(f"Hata Kodu: {response.status_code}")
            logger.error(f"Wikipedia hatası: {response.status_code}")
            
    except Exception as e:
        log(f"Hata: {e}")
        logger.error(f"Wikipedia hatası: {e}")

if __name__ == "__main__":
    wikipedia_run()