# Network Programming Tools (Python + CustomTkinter)

> 🇬🇧 **English** | 🇹🇷 [Türkçe açıklama için aşağı kaydırın](#-türkçe)

<p align="center">
  <img src="assets/screenshots/Main%20GUI.png" alt="Network Programming Tools Main GUI" width="720">
</p>

<p align="center">
  <a href="https://github.com/MuzafferMut/network-programming-tools/releases/latest">
    <img src="https://img.shields.io/badge/%E2%AC%87_DOWNLOAD_WINDOWS_APP-Latest_Release_(.exe)-2ea44f?style=for-the-badge" alt="Download Windows App from Releases">
  </a>
  <br>
  <sub>No Python setup required — download the standalone Windows binary from <a href="https://github.com/MuzafferMut/network-programming-tools/releases/latest">Releases</a>.</sub>
</p>

## About the Project & Motivation

This project was developed for a university **Network Programming** course to practice low-level socket communication, multi-threading, ARP/TCP scanning, UDP broadcasting, HTTP scraping, and custom application-layer protocols in Python.

Each module is designed in a **dual-mode** structure: it can run either independently from the terminal or through the unified dark-theme desktop interface.

> **Note:** The desktop UI, console prompts, and log messages are in Turkish.

### Transparency & Authorship Note
* **Hand-Written Core Modules:** All core networking logic and standalone modules (`A_device_scanner.py`, `B_port_scanner.py`, `C_FileTransfer_Client.py`, `C_FileTransfer_Server.py`, `D_Crawler.py`, `E_Wikipedia.py`, `F_Broadcast.py`, `ttt_server.py`, and `ttt_client.py`)—including socket handling, threading, and the custom JSON protocols for File Transfer and multiplayer Tic-Tac-Toe—were written **by hand** *(with the exception of the small MAC vendor API lookup helper in `A_device_scanner.py`, which is explicitly noted in its source comment)*.
* **AI-Assisted GUI & Packaging:** The unified **CustomTkinter** desktop wrapper (`main.py`), `callback`/logging hooks connecting the CLI modules to the UI, and repository documentation/packaging were built **with AI assistance** to present all tools in a single modern interface.

---

## Features & Modules

| Module | File | Description | Technologies |
| :--- | :--- | :--- | :--- |
| **Device Scanner** | `A_device_scanner.py` | Discovers active hosts on a local network via ARP requests, resolves hostnames, and looks up MAC vendors | `Scapy`, `Socket`, `Threading`, `Requests` |
| **Port Scanner** | `B_port_scanner.py` | Multi-threaded TCP port scanner with response latency and service name detection | `Socket`, `Threading` |
| **File Transfer** | `C_FileTransfer_Server.py`<br>`C_FileTransfer_Client.py` | Client–server file listing, upload, and download over TCP using a custom JSON header + binary stream | `TCP Socket`, `JSON`, `Threading` |
| **Web Crawler** | `D_Crawler.py` | Crawls links on a target webpage and downloads files matching a given extension | `Requests`, `BeautifulSoup4` |
| **Wikipedia Fetcher** | `E_Wikipedia.py` | Fetches Turkish Wikipedia article summaries via the Wikimedia REST API | `Requests`, `REST API` |
| **UDP Broadcast** | `F_Broadcast.py` | Sends and listens for LAN broadcast messages on UDP port `50000` | `UDP Socket`, `Threading` |
| **Tic-Tac-Toe** | `ttt_server.py`<br>`ttt_client.py` | Multi-room multiplayer Tic-Tac-Toe game over TCP with a custom newline-delimited JSON protocol | `TCP Socket`, `JSON`, `Threading` |

---

## Screenshots

<table>
  <tr>
    <td align="center"><strong>Device Scanner</strong></td>
    <td align="center"><strong>Port Scanner</strong></td>
    <td align="center"><strong>File Transfer Server</strong></td>
  </tr>
  <tr>
    <td align="center"><img src="assets/screenshots/Device%20Scanner%20OUTPUT.png" alt="Device Scanner Output" width="260"></td>
    <td align="center"><img src="assets/screenshots/Port%20Scanner%20OUTPUT.png" alt="Port Scanner Output" width="260"></td>
    <td align="center"><img src="assets/screenshots/File%20Transfer%20Server.png" alt="File Transfer Server" width="260"></td>
  </tr>
  <tr>
    <td align="center"><strong>File Transfer Client</strong></td>
    <td align="center"><strong>Tic-Tac-Toe (In-Game)</strong></td>
    <td align="center"><strong>Wikipedia Search</strong></td>
  </tr>
  <tr>
    <td align="center"><img src="assets/screenshots/File%20Transfer%20Send%20file.png" alt="File Transfer Client" width="260"></td>
    <td align="center"><img src="assets/screenshots/Game%20INGAME.png" alt="Tic-Tac-Toe In-Game" width="260"></td>
    <td align="center"><img src="assets/screenshots/Wikipedia%20OUTPUT.png" alt="Wikipedia Output" width="260"></td>
  </tr>
</table>

---

## Tic-Tac-Toe JSON Protocol

Communication between `ttt_server.py` and clients (`ttt_client.py` / GUI) uses newline-terminated (`\n`) JSON messages over TCP (default port `12345`):

| Flow | Direction | Type | Example Payload |
| :--- | :--- | :--- | :--- |
| Handshake | Client → Server | `HELLO` | `{"version": "1.0", "type": "HELLO", "data": {"name": "Player1"}}` |
| Handshake | Server → Client | `WELCOME` | `{"version": "1.0", "type": "WELCOME"}` |
| Lobby | Client → Server | `CREATE` / `JOIN` | `{"version": "1.0", "type": "JOIN", "data": {"room_id": "0"}}` |
| Lobby | Server → Client | `CREATE_SUCCESS` / `JOIN_SUCCESS` | `{"version": "1.0", "type": "CREATE_SUCCESS", "data": {"room_id": "0"}}` |
| Start | Server → Client | `START` | `{"version": "1.0", "type": "START", "data": {"rival_name": "Player2", "hamle": "X"}}` |
| Turn | Client → Server | `MOVE` | `{"version": "1.0", "type": "MOVE", "data": {"hamle": 5}}` |
| State | Server → Client | `STATE` | `{"version": "1.0", "type": "STATE", "data": {"board": [...], "turn": 0}}` |
| End | Server → Client | `RESULT` | `{"version": "1.0", "type": "RESULT", "data": {"result": "X_WIN", "board": [...]}}` |
| Exit | Client → Server | `LEAVE` | `{"version": "1.0", "type": "LEAVE"}` |
| Error | Server → Client | `ERROR` | `{"version": "1.0", "type": "ERROR", "data": {"message": "..."}}` |

---

## Setup & Usage

### Requirements
* **Python 3.10+** (tested on Python 3.12 / 3.14 on Windows)
* **[Npcap](https://npcap.com/)** (required on Windows for Scapy ARP scanning in `A_device_scanner.py`; run with Administrator privileges if raw packet capture requires elevation)

### Installation
```powershell
git clone https://github.com/MuzafferMut/network-programming-tools.git
cd network-programming-tools

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### Run Desktop GUI
```powershell
python main.py
```

### Run Standalone CLI Modules
Each core module can also be executed directly without the GUI:
```powershell
# Network & Web Tools
python A_device_scanner.py
python B_port_scanner.py
python D_Crawler.py
python E_Wikipedia.py
python F_Broadcast.py

# File Transfer (in separate terminals)
python C_FileTransfer_Server.py
python C_FileTransfer_Client.py

# Multiplayer Tic-Tac-Toe (in separate terminals)
python ttt_server.py
python ttt_client.py
```

### Build Standalone Windows Executable (Optional)
```powershell
pip install pyinstaller
pyinstaller main.spec
```

---

## Known Limitations
* **Educational Scope:** Some modules use fixed-size socket buffers (`1024` / `4096` bytes) without length-prefixed framing for File Transfer, and spawn a thread per IP/port in the scanners.
* **Platform Notes:** `main.py` calls `self.state('zoomed')` and `os.startfile(...)`, which target Windows; standalone CLI modules are cross-platform (with root/Npcap needed for Scapy ARP scans).
* **Log Files:** Running the app generates `logs.txt`, `ttt_server_logs.txt`, and `ttt_client_logs.txt` locally (all ignored by `.gitignore`).

---

## Project Structure
```text
network-programming-tools/
├── assets/
│   └── screenshots/
├── A_device_scanner.py
├── B_port_scanner.py
├── C_FileTransfer_Client.py
├── C_FileTransfer_Server.py
├── D_Crawler.py
├── E_Wikipedia.py
├── F_Broadcast.py
├── ttt_client.py
├── ttt_server.py
├── main.py
├── main.spec
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🇹🇷 Türkçe

> ⬇️ **Python kurulumu olmadan doğrudan çalıştır:** **[Releases bölümünden hazır Windows `.exe` sürümünü indir](https://github.com/MuzafferMut/network-programming-tools/releases/latest)**

### Proje Hakkında ve Motivasyon

Bu proje, üniversitedeki **Network Programming (Ağ Programlama)** dersi kapsamında Python ile soket programlama, multi-threading, ARP/TCP tarama, UDP broadcast, web tarama ve özel uygulama katmanı protokollerini pratiğe dökmek için geliştirilmiştir.

Projedeki modüller **dual-mode** (çift modlu) yapıdadır: her biri hem tek başına terminalden çalıştırılabilir hem de masaüstü arayüzü üzerinden yönetilebilir.

### Şeffaflık ve Geliştirme Notu
* **El Emeği Çekirdek Modüller:** Tüm temel ağ modülleri (`A_device_scanner.py`, `B_port_scanner.py`, `C_FileTransfer_Client.py`, `C_FileTransfer_Server.py`, `D_Crawler.py`, `E_Wikipedia.py`, `F_Broadcast.py`, `ttt_server.py` ve `ttt_client.py`) — soket yönetimi, threading akışları, dosya transferi ve çok oyunculu Tic-Tac-Toe JSON protokolleri dahil — **elle yazılmıştır** *(yalnızca `A_device_scanner.py` içindeki küçük MAC üretici API sorgu fonksiyonunda yapay zeka yardımı alındığı kod yorumunda ayrıca belirtilmiştir)*.
* **Yapay Zeka Destekli GUI & Paketleme:** Tüm bağımsız araçları tek bir modern pencerede toplayan **CustomTkinter** masaüstü arayüzü (`main.py`), CLI modüllerini arayüze bağlayan `callback`/loglama uyarlamaları ve depo dokümantasyonu **yapay zeka desteğiyle** hazırlanmıştır.

### Modüller
* **Device Scanner (`A_device_scanner.py`):** Yerel ağdaki aktif cihazları ARP paketleriyle tarar, hostname çözer ve MAC adresinden üretici bilgisini sorgular.
* **Port Scanner (`B_port_scanner.py`):** Belirtilen IP ve port aralığında çoklu thread ile açık TCP portlarını, servis adlarını ve gecikme sürelerini listeler.
* **File Transfer (`C_FileTransfer_Server.py` / `C_FileTransfer_Client.py`):** JSON başlık + binary veri akışı kullanan TCP tabanlı dosya listeleme, yükleme ve indirme sistemi.
* **Web Crawler (`D_Crawler.py`):** Verilen web sayfasındaki bağlantıları tarayıp seçilen uzantıdaki dosyaları indirir.
* **Wikipedia (`E_Wikipedia.py`):** Türkçe Wikipedia REST API üzerinden konu özetlerini çeker.
* **UDP Broadcast (`F_Broadcast.py`):** UDP `50000` portu üzerinden yerel ağa mesaj yayınlar ve arka planda gelen yayınları dinler.
* **Tic-Tac-Toe (`ttt_server.py` / `ttt_client.py`):** Oda oluşturma/katılma destekli, TCP üzerinden `\n` ile ayrılmış JSON mesajlarıyla çalışan çok oyunculu XOX oyunu.

### Kurulum ve Çalıştırma
1. Windows üzerinde `A_device_scanner.py` modülü için **[Npcap](https://npcap.com/)** kurulu olmalıdır.
2. Sanal ortamı oluşturup bağımlılıkları yükleyin:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Arayüzü başlatmak için:
   ```powershell
   python main.py
   ```
   *(İsterseniz `python A_device_scanner.py`, `python ttt_server.py`, `python ttt_client.py` gibi komutlarla modülleri doğrudan konsoldan da çalıştırabilirsiniz.)*

### Bilinen Kısıtlar
* Eğitim amaçlı kapsam nedeniyle Dosya Transferi modülünde sabit `1024`/`4096` byte `recv` tamponları kullanılmıştır; tarayıcı modüllerinde her hedef IP/port için ayrı thread açılır.
* `main.py` pencere büyütme (`zoomed`) ve klasör açma (`os.startfile`) işlemlerinde Windows hedeflidir; bağımsız CLI modülleri platform bağımsız çalışır.

---

## Lisans / License

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır. / Licensed under the [MIT License](LICENSE).
