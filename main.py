"""
Network Programming Tools - Modern GUI
Tüm ağ programlama modüllerini tek bir arayüzden yönetin.
"""

import sys
import os
import threading
import subprocess
import logging



# Ana uygulama için logger (A/logs.txt'ye yazar)
# Ana uygulama için logger (logs.txt'ye yazar)
LOG_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(LOG_DIR, "logs.txt")

main_logger = logging.getLogger("MainApp")
main_logger.setLevel(logging.INFO)
main_logger.handlers.clear()
main_file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
main_file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] [%(name)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
main_logger.addHandler(main_file_handler)
main_logger.addHandler(main_file_handler)
main_logger.propagate = False

# TTT Client (GUI) için özel logger (ttt_client_logs.txt'ye yazar)
TTT_CLIENT_LOG_FILE = os.path.join(LOG_DIR, "ttt_client_logs.txt")
ttt_client_logger = logging.getLogger("TicTacToeClientGUI")
ttt_client_logger.setLevel(logging.INFO)
ttt_client_logger.handlers.clear()
ttt_client_file_handler = logging.FileHandler(TTT_CLIENT_LOG_FILE, encoding='utf-8')
ttt_client_file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
ttt_client_logger.addHandler(ttt_client_file_handler)
ttt_client_logger.propagate = False

try:
    import customtkinter as ctk
except ImportError:
    print("customtkinter yükleniyor...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter"])
    import customtkinter as ctk

# Modülleri import et
# Modülleri import et
from A_device_scanner import device_scanner_run
from B_port_scanner import port_scanner_run
from D_Crawler import run_crawler
from E_Wikipedia import wikipedia_run
from F_Broadcast import send_broadcast, start_listener_thread, set_gui_callback, stop_listener
from ttt_server import server_baslat as ttt_server_baslat

# Tema ayarları
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ModuleCard(ctk.CTkFrame):
    """Modül kartı bileşeni - Sabit boyutlu, simetrik"""
    def __init__(self, parent, title, icon, description, command, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(
            corner_radius=15,
            fg_color=("#2b2b2b", "#1a1a2e"),
            border_width=1,
            border_color=("#3d3d3d", "#16213e"),
            width=220,
            height=140
        )
        self.pack_propagate(False)  # Sabit boyutu koru
        
        # İkon ve başlık (ortalanmış)
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(12, 5))
        
        # İkon sabit genişlikte
        icon_label = ctk.CTkLabel(
            header, 
            text=icon, 
            font=ctk.CTkFont(size=24),
            width=30
        )
        icon_label.pack(side="left")
        
        title_label = ctk.CTkLabel(
            header,
            text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#ffffff", "#e4e4e4")
        )
        title_label.pack(side="left", padx=5)
        
        # Açıklama
        desc_label = ctk.CTkLabel(
            self,
            text=description,
            font=ctk.CTkFont(size=11),
            text_color=("#888888", "#a0a0a0"),
            wraplength=180
        )
        desc_label.pack(fill="x", padx=12, pady=3)
        
        # Buton
        btn = ctk.CTkButton(
            self,
            text="Başlat",
            command=command,
            corner_radius=8,
            height=32,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("#0066cc", "#0052a3"),
            hover_color=("#0077ee", "#0066cc")
        )
        btn.pack(fill="x", padx=12, pady=(5, 12))


# ===== FILE TRANSFER GUI PENCERELERİ =====

class FileTransferClientWindow(ctk.CTkToplevel):
    """File Transfer Client GUI Penceresi"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("📤 File Transfer Client")
        self.geometry("600x550")
        self.minsize(550, 500)
        self.configure(fg_color=("#1a1a2e", "#0f0f1a"))
        
        # Pencereyi önde tut
        self.lift()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))
        
        # Bağlantı bilgileri
        self.ip = None
        self.port = None
        self.connected = False
        
        self._create_ui()
        self.focus()
    
    def _create_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=("#16213e", "#0a0a14"), height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        ctk.CTkLabel(
            header,
            text="📤 Dosya Transfer İstemcisi",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=20, pady=15)
        
        # Bağlantı Frame
        conn_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        conn_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            conn_frame,
            text="🔌 Sunucu Bağlantısı",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(conn_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(input_frame, text="IP:", width=50).pack(side="left")
        self.ip_entry = ctk.CTkEntry(input_frame, width=150, placeholder_text="127.0.0.1")
        self.ip_entry.pack(side="left", padx=5)
        self.ip_entry.insert(0, "127.0.0.1")
        
        ctk.CTkLabel(input_frame, text="Port:", width=50).pack(side="left", padx=(15, 0))
        self.port_entry = ctk.CTkEntry(input_frame, width=80, placeholder_text="12345")
        self.port_entry.pack(side="left", padx=5)
        self.port_entry.insert(0, "12345")
        
        # İşlem butonları
        action_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        action_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(
            action_frame,
            text="⚡ İşlemler",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        btn_frame = ctk.CTkFrame(action_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="📋 Dosyaları Listele",
            command=self._list_files,
            width=160,
            height=40,
            fg_color="#0066cc",
            hover_color="#0052a3"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📤 Dosya Gönder",
            command=self._send_file,
            width=160,
            height=40,
            fg_color="#00aa55",
            hover_color="#008844"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📥 Dosya İndir",
            command=self._download_file,
            width=160,
            height=40,
            fg_color="#cc6600",
            hover_color="#aa5500"
        ).pack(side="left", padx=5)
        
        # Konsol
        console_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        console_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        ctk.CTkLabel(
            console_frame,
            text="📋 Çıktı",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.console = ctk.CTkTextbox(
            console_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=("#0a0a14", "#050508"),
            text_color="#00ff00"
        )
        self.console.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self._log("Hazır. Sunucu bilgilerini girin ve işlem seçin.")
    
    def _log(self, message):
        self.console.configure(state="normal")
        self.console.insert("end", f"{message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")
    
    def _get_connection(self):
        try:
            ip = self.ip_entry.get().strip()
            port = int(self.port_entry.get().strip())
            return ip, port
        except:
            self._log("[HATA] Geçersiz IP veya port!")
            return None, None
    
    def _list_files(self):
        ip, port = self._get_connection()
        if not ip:
            return
        
        self._log(f"\n📋 Dosyalar listeleniyor... ({ip}:{port})")
        
        def do_list():
            import socket
            import json
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(5)
                s.connect((ip, port))
                s.send(json.dumps({"veri_turu": "dosyaları_listeleme_istegi"}).encode("utf-8"))
                cevap = json.loads(s.recv(1024).decode("utf-8"))
                
                if cevap["veri_turu"] == "dosyaları_listeleme_istegi_onay":
                    dosyalar = cevap.get("dosyalar", [])
                    if dosyalar:
                        self.after(0, lambda: self._log("─" * 40))
                        for i, dosya in enumerate(dosyalar, 1):
                            self.after(0, lambda d=dosya, n=i: self._log(f"  {n}. {d}"))
                        self.after(0, lambda: self._log("─" * 40))
                    else:
                        self.after(0, lambda: self._log("Sunucuda dosya yok."))
                else:
                    self.after(0, lambda: self._log("[HATA] İstek reddedildi."))
                s.close()
            except ConnectionRefusedError:
                self.after(0, lambda: self._log("[HATA] Sunucuya bağlanılamadı! Sunucu kapalı olabilir."))
            except socket.timeout:
                self.after(0, lambda: self._log("[HATA] Bağlantı zaman aşımına uğradı! Sunucu yanıt vermiyor."))
            except Exception as e:
                self.after(0, lambda err=str(e): self._log(f"[HATA] Bağlantı hatası: {err}"))
        
        threading.Thread(target=do_list, daemon=True).start()
    
    def _send_file(self):
        ip, port = self._get_connection()
        if not ip:
            return
        
        from tkinter import filedialog
        dosya_yolu = filedialog.askopenfilename(title="Gönderilecek dosyayı seçin")
        if not dosya_yolu:
            return
        
        self._log(f"\n📤 Dosya gönderiliyor: {os.path.basename(dosya_yolu)}")
        
        def do_send():
            import socket
            import json
            try:
                dosya_adi = os.path.basename(dosya_yolu)
                dosya_boyutu = os.path.getsize(dosya_yolu)
                
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((ip, port))
                s.send(json.dumps({
                    "veri_turu": "dosya_gonderme_istegi",
                    "dosya_adi": dosya_adi,
                    "dosya_boyutu": dosya_boyutu
                }).encode("utf-8"))
                
                cevap = json.loads(s.recv(1024).decode("utf-8"))
                if cevap["veri_turu"] == "dosya_gonderme_istegi_onay":
                    with open(dosya_yolu, "rb") as f:
                        while True:
                            veri = f.read(1024)
                            if not veri:
                                break
                            s.send(veri)
                    self.after(0, lambda: self._log("✓ Dosya başarıyla gönderildi!"))
                else:
                    self.after(0, lambda: self._log("[HATA] Sunucu isteği reddetti."))
                s.close()
            except ConnectionRefusedError:
                self.after(0, lambda: self._log("[HATA] Sunucuya bağlanılamadı! Sunucu kapalı olabilir."))
            except socket.timeout:
                self.after(0, lambda: self._log("[HATA] Bağlantı zaman aşımına uğradı!"))
            except Exception as e:
                self.after(0, lambda err=str(e): self._log(f"[HATA] Bağlantı hatası: {err}"))
        
        threading.Thread(target=do_send, daemon=True).start()
    
    def _download_file(self):
        ip, port = self._get_connection()
        if not ip:
            return
        
        dialog = ctk.CTkInputDialog(text="İndirilecek dosya adı:", title="Dosya İndir")
        dosya_adi = dialog.get_input()
        if not dosya_adi:
            return
        
        from tkinter import filedialog
        kayit_klasoru = filedialog.askdirectory(title="Kayıt klasörünü seçin")
        if not kayit_klasoru:
            return
        
        self._log(f"\n📥 Dosya indiriliyor: {dosya_adi}")
        
        def do_download():
            import socket
            import json
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(5)
                s.connect((ip, port))
                s.send(json.dumps({
                    "veri_turu": "dosya_alma_istegi",
                    "dosya_adi": dosya_adi,
                    "dosya_yolu": kayit_klasoru
                }).encode("utf-8"))
                
                cevap = json.loads(s.recv(1024).decode("utf-8"))
                if cevap["veri_turu"] == "dosya_alma_istegi_onay":
                    dosya_boyutu = cevap["dosya_boyutu"]
                    s.send(json.dumps({"veri_turu": "dosya_alma_istegi_hazir"}).encode("utf-8"))
                    
                    kayit_yolu = os.path.join(kayit_klasoru, dosya_adi)
                    with open(kayit_yolu, "wb") as f:
                        alinan = 0
                        while alinan < dosya_boyutu:
                            veri = s.recv(1024)
                            if not veri:
                                break
                            f.write(veri)
                            alinan += len(veri)
                    self.after(0, lambda: self._log(f"✓ Dosya indirildi: {kayit_yolu}"))
                elif cevap["veri_turu"] == "dosya_alma_istegi_red_bulunamadi":
                    self.after(0, lambda: self._log("[HATA] Dosya sunucuda bulunamadı!"))
                else:
                    self.after(0, lambda: self._log("[HATA] İstek reddedildi."))
                s.close()
            except ConnectionRefusedError:
                self.after(0, lambda: self._log("[HATA] Sunucuya bağlanılamadı! Sunucu kapalı olabilir."))
            except socket.timeout:
                self.after(0, lambda: self._log("[HATA] Bağlantı zaman aşımına uğradı!"))
            except Exception as e:
                self.after(0, lambda err=str(e): self._log(f"[HATA] Bağlantı hatası: {err}"))
        
        threading.Thread(target=do_download, daemon=True).start()


# ===== TIC-TAC-TOE GUI PENCERELERİ =====

class TicTacToeServerWindow(ctk.CTkToplevel):
    """Tic-Tac-Toe Server GUI Penceresi"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("🎮 Tic-Tac-Toe Server")
        self.geometry("500x450")
        self.minsize(450, 400)
        self.configure(fg_color=("#1a1a2e", "#0f0f1a"))
        
        self.server_running = False
        self.server_socket = None
        
        # Pencereyi önde tut
        self.lift()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))
        
        self._create_ui()
        self.focus()
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=("#16213e", "#0a0a14"), height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        ctk.CTkLabel(
            header,
            text="🎮 Tic-Tac-Toe Sunucusu",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=20, pady=15)
        
        # Ayarlar Frame
        settings_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        settings_frame.pack(fill="x", padx=15, pady=15)
        
        input_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(input_frame, text="IP:", width=40).pack(side="left")
        self.ip_entry = ctk.CTkEntry(input_frame, width=120)
        self.ip_entry.pack(side="left", padx=5)
        self.ip_entry.insert(0, "0.0.0.0")
        
        ctk.CTkLabel(input_frame, text="Port:", width=40).pack(side="left", padx=(15, 0))
        self.port_entry = ctk.CTkEntry(input_frame, width=80)
        self.port_entry.pack(side="left", padx=5)
        self.port_entry.insert(0, "12345")
        
        self.start_btn = ctk.CTkButton(
            input_frame,
            text="▶️ Başlat",
            command=self._toggle_server,
            width=100,
            height=35,
            fg_color="#00aa55",
            hover_color="#008844"
        )
        self.start_btn.pack(side="left", padx=15)
        
        self.status_label = ctk.CTkLabel(
            settings_frame,
            text="⚫ Sunucu Kapalı",
            font=ctk.CTkFont(size=13),
            text_color="#888888"
        )
        self.status_label.pack(pady=(0, 10))
        
        # Konsol
        console_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        console_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        ctk.CTkLabel(
            console_frame,
            text="📋 Sunucu Logları",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.console = ctk.CTkTextbox(
            console_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=("#0a0a14", "#050508"),
            text_color="#00ff00"
        )
        self.console.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self._log("Sunucu hazır. Başlatmak için butona tıklayın.")
    
    def _log(self, message):
        self.console.configure(state="normal")
        self.console.insert("end", f"{message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")
    
    def _log_ts(self, message):
        self.after(0, lambda m=message: self._log(m))
    
    def _toggle_server(self):
        if not self.server_running:
            self._start_server()
        else:
            self._stop_server()
    
    def _start_server(self):
        import subprocess
        try:
            ip = self.ip_entry.get().strip()
            port = self.port_entry.get().strip()
            
            self.server_running = True
            self.start_btn.configure(text="⏹️ Durdur", fg_color="#cc3333", hover_color="#aa2222")
            self.status_label.configure(text="🟢 Sunucu Aktif", text_color="#00ff00")
            self.ip_entry.configure(state="disabled")
            self.port_entry.configure(state="disabled")
            
            self._log(f"\n🚀 Sunucu başlatılıyor... {ip}:{port}")
            
            # Sunucuyu thread olarak çalıştır
            self.server_thread = threading.Thread(
                target=ttt_server_baslat,
                args=(ip, int(port)),
                daemon=True
            )
            self.server_thread.start()
            
            self._log("✓ Sunucu başlatıldı.")
            self._log("Oyuncular bağlantı bekliyor...")
            main_logger.info(f"TTT Server başlatıldı: {ip}:{port}")
            
        except Exception as e:
            self._log(f"[HATA] {e}")
            self._stop_server()
    
    def _stop_server(self):
        self.server_running = False
        self.start_btn.configure(text="▶️ Başlat", fg_color="#00aa55", hover_color="#008844")
        self.status_label.configure(text="⚫ Sunucu Kapalı", text_color="#888888")
        self.ip_entry.configure(state="normal")
        self.port_entry.configure(state="normal")
        
        if hasattr(self, 'server_thread') and self.server_thread:
            # Thread daemon olduğu için otomatik kapanacak
            pass
        
        self._log("⏹️ Sunucu durduruldu.")
        main_logger.info("TTT Server durduruldu")
    
    def _on_closing(self):
        if self.server_running:
            self._stop_server()
        self.destroy()


class TicTacToeClientWindow(ctk.CTkToplevel):
    """Tic-Tac-Toe Client GUI Penceresi - Oyun Tahtası"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("🎯 Tic-Tac-Toe")
        self.geometry("450x720")
        self.minsize(400, 680)
        self.configure(fg_color=("#1a1a2e", "#0f0f1a"))
        
        # Pencereyi önde tut
        self.lift()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))
        
        self.socket = None
        self.connected = False
        self.my_symbol = None
        self.my_turn = False
        self.rival_name = None
        self.game_active = False
        self.board = [" "] * 9
        self.buttons = []
        
        self._create_ui()
        self.focus()
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=("#16213e", "#0a0a14"), height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        ctk.CTkLabel(
            header,
            text="🎯 Tic-Tac-Toe",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=20, pady=15)
        
        # Bağlantı Frame
        conn_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        conn_frame.pack(fill="x", padx=15, pady=10)
        
        input_frame = ctk.CTkFrame(conn_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(input_frame, text="IP:", width=35).pack(side="left")
        self.ip_entry = ctk.CTkEntry(input_frame, width=100)
        self.ip_entry.pack(side="left", padx=3)
        self.ip_entry.insert(0, "127.0.0.1")
        
        ctk.CTkLabel(input_frame, text="Port:", width=35).pack(side="left")
        self.port_entry = ctk.CTkEntry(input_frame, width=60)
        self.port_entry.pack(side="left", padx=3)
        self.port_entry.insert(0, "12345")
        
        ctk.CTkLabel(input_frame, text="İsim:", width=35).pack(side="left")
        self.name_entry = ctk.CTkEntry(input_frame, width=80)
        self.name_entry.pack(side="left", padx=3)
        self.name_entry.insert(0, "Oyuncu")
        
        btn_frame = ctk.CTkFrame(conn_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        self.connect_btn = ctk.CTkButton(
            btn_frame,
            text="🔗 Bağlan",
            command=self._connect,
            width=120,
            height=35,
            fg_color="#0066cc",
            hover_color="#0052a3"
        )
        self.connect_btn.pack(side="left", padx=5)
        
        self.create_btn = ctk.CTkButton(
            btn_frame,
            text="➕ Oda Oluştur",
            command=lambda: self._room_action("create"),
            width=120,
            height=35,
            fg_color="#00aa55",
            hover_color="#008844",
            state="disabled"
        )
        self.create_btn.pack(side="left", padx=5)
        
        self.join_btn = ctk.CTkButton(
            btn_frame,
            text="🚪 Odaya Katıl",
            command=lambda: self._room_action("join"),
            width=120,
            height=35,
            fg_color="#cc6600",
            hover_color="#aa5500",
            state="disabled"
        )
        self.join_btn.pack(side="left", padx=5)
        
        # Durum ve Lobiye Dön satırı
        status_row = ctk.CTkFrame(self, fg_color="transparent")
        status_row.pack(fill="x", padx=15, pady=5)
        
        self.status_label = ctk.CTkLabel(
            status_row,
            text="Bağlantı bekleniyor...",
            font=ctk.CTkFont(size=14),
            text_color="#888888"
        )
        self.status_label.pack(side="left")
        
        # Lobiye Dön butonu (başlangıçta gizli)
        self.lobby_btn = ctk.CTkButton(
            status_row,
            text="🏠 Lobiye Dön",
            command=self._return_to_lobby,
            width=110,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#6633cc",
            hover_color="#5522aa"
        )
        # Başlangıçta gösterme - pack_forget ile gizli
        
        # Rakip bilgisi (sol alt - butonların altında)
        self.rival_label = ctk.CTkLabel(
            conn_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#aaaaaa",
            anchor="w"
        )
        self.rival_label.pack(fill="x", padx=15, pady=(0, 10))
        
        # Oyun Tahtası
        board_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=15)
        board_frame.pack(padx=15, pady=10)
        
        for i in range(3):
            for j in range(3):
                btn = ctk.CTkButton(
                    board_frame,
                    text="",
                    width=100,
                    height=100,
                    font=ctk.CTkFont(size=48, weight="bold"),
                    fg_color=("#3d3d3d", "#252540"),
                    hover_color=("#4d4d4d", "#353550"),
                    command=lambda idx=i*3+j: self._make_move(idx),
                    state="disabled"
                )
                btn.grid(row=i, column=j, padx=5, pady=5)
                self.buttons.append(btn)
        
        # Konsol
        console_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        console_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        self.console = ctk.CTkTextbox(
            console_frame,
            height=80,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=("#0a0a14", "#050508"),
            text_color="#00ff00"
        )
        self.console.pack(fill="both", expand=True, padx=10, pady=10)
        
        self._log("Sunucuya bağlanın ve oda oluşturun/katılın.")
    
    def _log(self, message):
        self.console.configure(state="normal")
        self.console.insert("end", f"{message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")
    
    def _log_ts(self, message):
        self.after(0, lambda m=message: self._log(m))
    
    def _update_status(self, text, color="#888888"):
        self.after(0, lambda: self.status_label.configure(text=text, text_color=color))
    
    def _connect(self):
        import socket
        import json
        
        try:
            ip = self.ip_entry.get().strip()
            port = int(self.port_entry.get().strip())
            name = self.name_entry.get().strip() or "Oyuncu"
            
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((ip, port))
            
            # HELLO mesajı gönder
            hello = {"version": "1.0", "type": "HELLO", "data": {"name": name}}
            self.socket.send((json.dumps(hello) + "\n").encode())
            
            self.connected = True
            self.connect_btn.configure(state="disabled")
            self.create_btn.configure(state="normal")
            self.join_btn.configure(state="normal")
            self.ip_entry.configure(state="disabled")
            self.port_entry.configure(state="disabled")
            self.name_entry.configure(state="disabled")
            
            self._log(f"✓ Sunucuya bağlanıldı: {ip}:{port}")
            self._update_status("Bağlandı. Oda oluşturun veya katılın.", "#00ff00")
            main_logger.info(f"TTT Client bağlandı: {ip}:{port}")
            ttt_client_logger.info(f"Client (GUI): Sunucuya bağlanıldı {ip}:{port}")
            
            # Dinleme thread'i başlat
            threading.Thread(target=self._listen_server, daemon=True).start()
            
        except ConnectionRefusedError:
            self._log("[HATA] Sunucuya bağlanılamadı! Sunucu kapalı olabilir.")
            self._update_status("Bağlantı başarısız!", "#ff0000")
        except Exception as e:
            self._log(f"[HATA] {e}")
    
    def _room_action(self, action):
        import json
        
        if action == "create":
            msg = {"version": "1.0", "type": "CREATE"}
            self.socket.send((json.dumps(msg) + "\n").encode())
            self._log("Oda oluşturuluyor...")
        elif action == "join":
            dialog = ctk.CTkInputDialog(text="Oda ID:", title="Odaya Katıl")
            room_id = dialog.get_input()
            if room_id:
                msg = {"version": "1.0", "type": "JOIN", "data": {"room_id": room_id}}
                self.socket.send((json.dumps(msg) + "\n").encode())
                self._log(f"Oda {room_id}'ye katılınıyor...")
        
        self.create_btn.configure(state="disabled")
        self.join_btn.configure(state="disabled")
    
    def _listen_server(self):
        import json
        
        reader = self.socket.makefile('r', encoding='utf-8')
        try:
            while self.connected:
                line = reader.readline()
                if not line:
                    self._log_ts("Sunucu bağlantısı kesildi.")
                    self.connected = False
                    break
                
                data = json.loads(line)
                self._handle_message(data)
        except Exception as e:
            if self.connected:
                self._log_ts(f"[HATA] {e}")
        finally:
            self.connected = False
    
    def _handle_message(self, data):
        msg_type = data.get("type")
        msg_data = data.get("data", {})
        
        if msg_type == "WELCOME":
            self._log_ts("Sunucu: Hoş geldin!")
            
        elif msg_type == "CREATE_SUCCESS":
            room_id = msg_data.get("room_id")
            self._log_ts(f"✓ Oda oluşturuldu! ID: {room_id}")
            self._update_status(f"Oda {room_id} - Rakip bekleniyor...", "#ffaa00")
            ttt_client_logger.info(f"Client (GUI): Oda {room_id} oluşturuldu.")
            
        elif msg_type == "JOIN_SUCCESS":
            room_id = msg_data.get("room_id")
            self._log_ts(f"✓ Oda {room_id}'ye katıldın!")
            ttt_client_logger.info(f"Client (GUI): Oda {room_id}'ye katıldı.")
            
        elif msg_type == "START":
            self.my_symbol = msg_data.get("hamle")
            self.rival_name = msg_data.get("rival_name")
            self.game_active = True
            self._log_ts(f"🎮 OYUN BAŞLADI! Rakip: {self.rival_name}")
            self._log_ts(f"Senin sembolün: {self.my_symbol}")
            ttt_client_logger.info(f"Client (GUI): Oyun başladı. Sembol: {self.my_symbol}, Rakip: {self.rival_name}")
            
            # Rakip adını göster
            self.after(0, lambda: self.rival_label.configure(text=f"🎯 Rakip: {self.rival_name}"))
            
            # X her zaman ilk oynar
            self.my_turn = (self.my_symbol == "X")
            self._enable_board(self.my_turn)
            
            if self.my_turn:
                self._update_status(f"SIRA SİZDE! ({self.my_symbol})", "#00ff00")
            else:
                self._update_status(f"Rakibin sırası... ({self.my_symbol})", "#ffaa00")
            
        elif msg_type == "STATE":
            self.board = msg_data.get("board", self.board)
            turn = msg_data.get("turn")
            self._update_board()
            
            ttt_client_logger.info(f"Client (GUI): Tahta güncellendi: {self.board}")
            
            self.my_turn = (turn == 0 and self.my_symbol == "X") or (turn == 1 and self.my_symbol == "O")
            self._enable_board(self.my_turn)
            
            if self.my_turn:
                self._update_status(f"SIRA SİZDE! ({self.my_symbol})", "#00ff00")
            else:
                self._update_status("Rakibin sırası...", "#ffaa00")
            
        elif msg_type == "RESULT":
            result = msg_data.get("result")
            ttt_client_logger.info(f"Client (GUI): Oyun bitti. Sonuç: {result}")
            if "board" in msg_data:
                self.board = msg_data["board"]
                self._update_board()
            
            self._enable_board(False)
            
            if result == "X_WIN":
                if self.my_symbol == "X":
                    self._update_status("🏆 KAZANDINIZ!", "#00ff00")
                    self._log_ts("🎉 Tebrikler, kazandınız!")
                else:
                    self._update_status("😔 Kaybettiniz", "#ff0000")
                    self._log_ts("Maalesef kaybettiniz.")
            elif result == "O_WIN":
                if self.my_symbol == "O":
                    self._update_status("🏆 KAZANDINIZ!", "#00ff00")
                    self._log_ts("🎉 Tebrikler, kazandınız!")
                else:
                    self._update_status("😔 Kaybettiniz", "#ff0000")
                    self._log_ts("Maalesef kaybettiniz.")
            elif result == "DRAW":
                self._update_status("🤝 BERABERE!", "#ffaa00")
                self._log_ts("Oyun berabere bitti!")
            elif result == "LEAVE_ENEMY":
                self._update_status("🏆 Rakip ayrıldı - GALİP!", "#00ff00")
                self._log_ts("Rakip oyundan ayrıldı. Hükmen galipsiniz!")
            elif result == "LEAVE":
                self._update_status("Oyundan ayrıldınız", "#888888")
            
            # Oyun bitti - Lobiye Dön butonunu göster
            self.game_active = False
            self.after(0, lambda: self.lobby_btn.pack(side="right", padx=10))
                
        elif msg_type == "ERROR":
            error_msg = msg_data.get("message", "Bilinmeyen hata")
            self._log_ts(f"[HATA] {error_msg}")
            ttt_client_logger.error(f"Client (GUI): Hata - {error_msg}")
    
    def _update_board(self):
        """Tahtayı güncelle"""
        def update():
            for i, val in enumerate(self.board):
                text = val if val != " " else ""
                color = "#ff6666" if val == "X" else "#6666ff" if val == "O" else "#ffffff"
                self.buttons[i].configure(text=text, text_color=color)
        self.after(0, update)
    
    def _enable_board(self, enable):
        """Tahta butonlarını aktif/pasif yap"""
        def update():
            for i, btn in enumerate(self.buttons):
                if enable and self.board[i] == " ":
                    btn.configure(state="normal")
                else:
                    btn.configure(state="disabled")
        self.after(0, update)
    
    def _make_move(self, idx):
        """Hamle yap"""
        import json
        
        if not self.my_turn or self.board[idx] != " ":
            return
        
        msg = {"version": "1.0", "type": "MOVE", "data": {"hamle": idx + 1}}
        self.socket.send((json.dumps(msg) + "\n").encode())
        ttt_client_logger.info(f"Client (GUI): Hamle gönderildi -> Hücre {idx + 1}")
        self._enable_board(False)
    
    def _return_to_lobby(self):
        """Lobiye dön - tahtayı sıfırla ve yeniden bağlanmaya hazırla"""
        # Tahtayı sıfırla
        self.board = [" "] * 9
        self.my_symbol = None
        self.my_turn = False
        self.rival_name = None
        self.game_active = False
        
        # Socket'i kapat (sunucu zaten kapatmış olabilir)
        try:
            if self.socket:
                self.socket.close()
        except:
            pass
        self.socket = None
        self.connected = False
        
        # UI güncelle
        for btn in self.buttons:
            btn.configure(text="", state="disabled")
        
        # Rakip labelını temizle
        self.rival_label.configure(text="")
        
        # Lobiye dön butonunu gizle
        self.lobby_btn.pack_forget()
        
        # Tüm giriş alanlarını aktif et
        self.ip_entry.configure(state="normal")
        self.port_entry.configure(state="normal")
        self.name_entry.configure(state="normal")
        
        # Bağlantı butonlarını güncelle
        self.connect_btn.configure(state="normal")
        self.create_btn.configure(state="disabled")
        self.join_btn.configure(state="disabled")
        
        # Durumu güncelle
        self._update_status("Lobiye döndünüz. Yeniden bağlanın.", "#00ff00")
        self._log("\n🏠 Lobiye döndünüz. Yeniden bağlanıp yeni oyun başlatabilirsiniz.")
    
    def _on_closing(self):
        import json
        
        if self.connected and self.socket:
            try:
                msg = {"version": "1.0", "type": "LEAVE"}
                self.socket.send((json.dumps(msg) + "\n").encode())
                self.socket.close()
            except:
                pass
        self.connected = False
        main_logger.info("TTT Client kapatıldı")
        self.destroy()


class FileTransferServerWindow(ctk.CTkToplevel):
    """File Transfer Server GUI Penceresi"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("📥 File Transfer Server")
        self.geometry("600x500")
        self.minsize(550, 450)
        self.configure(fg_color=("#1a1a2e", "#0f0f1a"))
        
        self.server_running = False
        self.server_thread = None
        
        # Pencereyi önde tut
        self.lift()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))
        
        self._create_ui()
        self.focus()
        
        # Pencere kapatılırken sunucuyu durdur
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=("#16213e", "#0a0a14"), height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        ctk.CTkLabel(
            header,
            text="📥 Dosya Transfer Sunucusu",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=20, pady=15)
        
        # Ayarlar Frame
        settings_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        settings_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            settings_frame,
            text="⚙️ Sunucu Ayarları",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(input_frame, text="Port:", width=50).pack(side="left")
        self.port_entry = ctk.CTkEntry(input_frame, width=100, placeholder_text="12345")
        self.port_entry.pack(side="left", padx=5)
        self.port_entry.insert(0, "12345")
        
        ctk.CTkLabel(input_frame, text="Depo:", width=50).pack(side="left", padx=(20, 0))
        self.depo_entry = ctk.CTkEntry(input_frame, width=200)
        self.depo_entry.pack(side="left", padx=5)
        default_depo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Server Storage")
        self.depo_entry.insert(0, default_depo)
        
        # Klasör aç butonu
        ctk.CTkButton(
            input_frame,
            text="📂",
            command=self._open_folder,
            width=35,
            height=28,
            fg_color="#555555",
            hover_color="#666666"
        ).pack(side="left", padx=5)
        
        # Kontrol butonları
        control_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        control_frame.pack(fill="x", padx=15, pady=(5, 15))
        
        self.start_btn = ctk.CTkButton(
            control_frame,
            text="▶️ Sunucuyu Başlat",
            command=self._toggle_server,
            width=180,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#00aa55",
            hover_color="#008844"
        )
        self.start_btn.pack(side="left", padx=5)
        
        self.status_label = ctk.CTkLabel(
            control_frame,
            text="⚫ Sunucu Kapalı",
            font=ctk.CTkFont(size=13),
            text_color="#888888"
        )
        self.status_label.pack(side="left", padx=20)
        
        # Konsol
        console_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a2e"), corner_radius=10)
        console_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        ctk.CTkLabel(
            console_frame,
            text="📋 Sunucu Logları",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.console = ctk.CTkTextbox(
            console_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=("#0a0a14", "#050508"),
            text_color="#00ff00"
        )
        self.console.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self._log("Sunucu bekleniyor. Başlatmak için butona tıklayın.")
    
    def _log(self, message):
        self.console.configure(state="normal")
        self.console.insert("end", f"{message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")
    
    def _log_threadsafe(self, message):
        self.after(0, lambda: self._log(message))
    
    def _open_folder(self):
        """Depo klasörünü dosya gezgininde açar"""
        depo_yolu = self.depo_entry.get().strip()
        if os.path.exists(depo_yolu):
            os.startfile(depo_yolu)
        else:
            # Klasör yoksa oluştur ve aç
            try:
                os.makedirs(depo_yolu)
                os.startfile(depo_yolu)
            except Exception as e:
                self._log(f"[HATA] Klasör açılamadı: {e}")
    
    def _toggle_server(self):
        if not self.server_running:
            self._start_server()
        else:
            self._stop_server()
    
    def _start_server(self):
        try:
            port = int(self.port_entry.get().strip())
            depo_yolu = self.depo_entry.get().strip()
            
            if not os.path.exists(depo_yolu):
                os.makedirs(depo_yolu)
            
            self.server_running = True
            self.start_btn.configure(text="⏹️ Sunucuyu Durdur", fg_color="#cc3333", hover_color="#aa2222")
            self.status_label.configure(text="🟢 Sunucu Aktif", text_color="#00ff00")
            self.port_entry.configure(state="disabled")
            self.depo_entry.configure(state="disabled")
            
            self._log(f"\n🚀 Sunucu başlatılıyor... Port: {port}")
            
            self.server_thread = threading.Thread(
                target=self._run_server,
                args=(port, depo_yolu),
                daemon=True
            )
            self.server_thread.start()
            
        except Exception as e:
            self._log(f"[HATA] {e}")
    
    def _stop_server(self):
        self.server_running = False
        self.start_btn.configure(text="▶️ Sunucuyu Başlat", fg_color="#00aa55", hover_color="#008844")
        self.status_label.configure(text="⚫ Sunucu Kapalı", text_color="#888888")
        self.port_entry.configure(state="normal")
        self.depo_entry.configure(state="normal")
        self._log("⏹️ Sunucu durduruldu.")
    
    def _run_server(self, port, depo_yolu):
        import socket
        import json
        
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.settimeout(1.0)
            server.bind(("0.0.0.0", port))
            server.listen(5)
            self._log_threadsafe(f"✓ Sunucu dinlemede: 0.0.0.0:{port}")
            self._log_threadsafe(f"📁 Depo: {depo_yolu}")
            
            while self.server_running:
                try:
                    client, addr = server.accept()
                    self._log_threadsafe(f"📡 Bağlantı: {addr[0]}:{addr[1]}")
                    threading.Thread(
                        target=self._handle_client,
                        args=(client, addr, depo_yolu),
                        daemon=True
                    ).start()
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.server_running:
                        self._log_threadsafe(f"[HATA] {e}")
            
            server.close()
        except Exception as e:
            self._log_threadsafe(f"[HATA] Sunucu başlatılamadı: {e}")
            self.after(0, self._stop_server)
    
    def _handle_client(self, client, addr, depo_yolu):
        import json
        try:
            data = client.recv(1024).decode("utf-8")
            header = json.loads(data)
            
            if header["veri_turu"] == "dosyaları_listeleme_istegi":
                dosyalar = os.listdir(depo_yolu) if os.path.exists(depo_yolu) else []
                client.send(json.dumps({
                    "veri_turu": "dosyaları_listeleme_istegi_onay",
                    "dosyalar": dosyalar
                }).encode("utf-8"))
                self._log_threadsafe(f"📋 {addr[0]} dosya listesi aldı")
                
            elif header["veri_turu"] == "dosya_gonderme_istegi":
                dosya_adi = header["dosya_adi"]
                dosya_boyutu = header["dosya_boyutu"]
                client.send(json.dumps({"veri_turu": "dosya_gonderme_istegi_onay"}).encode("utf-8"))
                
                dosya_yolu = os.path.join(depo_yolu, dosya_adi)
                with open(dosya_yolu, "wb") as f:
                    alinan = 0
                    while alinan < dosya_boyutu:
                        veri = client.recv(1024)
                        if not veri:
                            break
                        f.write(veri)
                        alinan += len(veri)
                self._log_threadsafe(f"📥 Dosya alındı: {dosya_adi}")
                
            elif header["veri_turu"] == "dosya_alma_istegi":
                dosya_adi = header["dosya_adi"]
                dosya_yolu = os.path.join(depo_yolu, dosya_adi)
                
                if os.path.exists(dosya_yolu):
                    dosya_boyutu = os.path.getsize(dosya_yolu)
                    client.send(json.dumps({
                        "veri_turu": "dosya_alma_istegi_onay",
                        "dosya_boyutu": dosya_boyutu
                    }).encode("utf-8"))
                    
                    cevap = json.loads(client.recv(1024).decode("utf-8"))
                    if cevap["veri_turu"] == "dosya_alma_istegi_hazir":
                        with open(dosya_yolu, "rb") as f:
                            while True:
                                veri = f.read(1024)
                                if not veri:
                                    break
                                client.send(veri)
                        self._log_threadsafe(f"📤 Dosya gönderildi: {dosya_adi}")
                else:
                    client.send(json.dumps({"veri_turu": "dosya_alma_istegi_red_bulunamadi"}).encode("utf-8"))
                    
        except Exception as e:
            self._log_threadsafe(f"[HATA] İstemci hatası: {e}")
        finally:
            client.close()
    
    def _on_closing(self):
        self._stop_server()
        self.destroy()


class NetworkToolsApp(ctk.CTk):
    """Ana uygulama penceresi"""
    
    def __init__(self):
        super().__init__()
        
        self.title("🌐 Network Programming Tools")
        
        # Tam ekran başlat ve yeniden boyutlandırmayı devre dışı bırak
        self.state('zoomed')  # Windows'ta tam ekran
        self.resizable(False, False)  # Boyut değiştirmeyi engelle
        
        # Ana grid yapısı
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Content
        self.grid_rowconfigure(2, weight=0)  # Broadcast bar
        self.grid_rowconfigure(3, weight=0)  # Console
        
        self._create_header()
        self._create_content()
        self._create_broadcast_bar()
        self._create_console()
        
        # Broadcast listener'ı başlat
        self._start_broadcast_listener()
        
        # Pencere kapatılırken cleanup
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_header(self):
        """Üst başlık alanı"""
        header = ctk.CTkFrame(self, fg_color=("#1a1a2e", "#0f0f1a"), height=80)
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header.grid_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="🌐 Network Programming Tools",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#ffffff"
        )
        title.pack(side="left", padx=30, pady=20)
        
        subtitle = ctk.CTkLabel(
            header,
            text="v1.0 | Muzaffer Mut",
            font=ctk.CTkFont(size=14),
            text_color="#888888"
        )
        subtitle.pack(side="left", padx=10, pady=20)
    
    def _create_content(self):
        """Modül kartları alanı - 4 modül yan yana, tek sayfa"""
        content = ctk.CTkFrame(
            self, 
            fg_color="transparent"
        )
        content.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        # İlk satır: Ağ Araçları + Dosya Araçları (başlıklar yan yana)
        row1_container = ctk.CTkFrame(content, fg_color="transparent")
        row1_container.pack(fill="x", pady=(5, 5))
        
        # Sol taraf: Ağ Araçları
        network_section = ctk.CTkFrame(row1_container, fg_color="transparent")
        network_section.pack(side="left")
        
        network_label = ctk.CTkLabel(
            network_section,
            text="📡 Ağ Araçları",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffffff",
            anchor="w"
        )
        network_label.pack(fill="x", pady=(0, 8))
        
        network_cards = ctk.CTkFrame(network_section, fg_color="transparent")
        network_cards.pack(fill="x")
        
        network_modules = [
            ("Device Scanner", "🔍", "Ağdaki cihazları tarar", self._run_device_scanner),
            ("Port Scanner", "🔌", "Açık portları tarar", self._run_port_scanner),
        ]
        
        for name, icon, desc, cmd in network_modules:
            card = ModuleCard(network_cards, title=name, icon=icon, description=desc, command=cmd)
            card.pack(side="left", padx=10)
        
        # Sağ taraf: Dosya Araçları
        file_section = ctk.CTkFrame(row1_container, fg_color="transparent")
        file_section.pack(side="left", padx=(20, 0))
        
        file_label = ctk.CTkLabel(
            file_section,
            text="📁 Dosya Araçları",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffffff",
            anchor="w"
        )
        file_label.pack(fill="x", pady=(0, 8))
        
        file_cards = ctk.CTkFrame(file_section, fg_color="transparent")
        file_cards.pack(fill="x")
        
        file_modules = [
            ("FT Client", "📤", "Dosya gönder/al", self._run_ft_client),
            ("FT Server", "📥", "Dosya sunucusu", self._run_ft_server),
        ]
        
        for name, icon, desc, cmd in file_modules:
            card = ModuleCard(file_cards, title=name, icon=icon, description=desc, command=cmd)
            card.pack(side="left", padx=10)
        
        # İkinci satır: Web Araçları + Oyun Araçları (başlıklar yan yana)
        row2_container = ctk.CTkFrame(content, fg_color="transparent")
        row2_container.pack(fill="x", pady=(15, 5))
        
        # Sol taraf: Web Araçları
        web_section = ctk.CTkFrame(row2_container, fg_color="transparent")
        web_section.pack(side="left")
        
        web_label = ctk.CTkLabel(
            web_section,
            text="🌍 Web Araçları",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffffff",
            anchor="w"
        )
        web_label.pack(fill="x", pady=(0, 8))
        
        web_cards = ctk.CTkFrame(web_section, fg_color="transparent")
        web_cards.pack(fill="x")
        
        web_modules = [
            ("Web Crawler", "🕷️", "Web'den dosya indir", self._run_crawler),
            ("Wikipedia", "📚", "Bilgi çek", self._run_wikipedia),
        ]
        
        for name, icon, desc, cmd in web_modules:
            card = ModuleCard(web_cards, title=name, icon=icon, description=desc, command=cmd)
            card.pack(side="left", padx=10)
        
        # Sağ taraf: Oyun Araçları
        game_section = ctk.CTkFrame(row2_container, fg_color="transparent")
        game_section.pack(side="left", padx=(20, 0))
        
        game_label = ctk.CTkLabel(
            game_section,
            text="🎮 Oyun Araçları",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffffff",
            anchor="w"
        )
        game_label.pack(fill="x", pady=(0, 8))
        
        game_cards = ctk.CTkFrame(game_section, fg_color="transparent")
        game_cards.pack(fill="x")
        
        game_modules = [
            ("TTT Server", "🖥️", "Oyun sunucusu", self._run_ttt_server),
            ("TTT Client", "🎯", "Oyuna katıl", self._run_ttt_client),
        ]
        
        for name, icon, desc, cmd in game_modules:
            card = ModuleCard(game_cards, title=name, icon=icon, description=desc, command=cmd)
            card.pack(side="left", padx=10)
    
    def _create_broadcast_bar(self):
        """Broadcast gönderme ve durum çubuğu"""
        bar = ctk.CTkFrame(self, fg_color=("#1a1a2e", "#0f0f1a"), height=60)
        bar.grid(row=2, column=0, sticky="ew", padx=0, pady=0)
        bar.grid_propagate(False)
        
        # Sol: Broadcast durumu
        status_frame = ctk.CTkFrame(bar, fg_color="transparent")
        status_frame.pack(side="left", padx=20, pady=10)
        
        self.broadcast_status = ctk.CTkLabel(
            status_frame,
            text="📢 Broadcast Dinleyici: Aktif",
            font=ctk.CTkFont(size=12),
            text_color="#00cc66"
        )
        self.broadcast_status.pack(side="left")
        
        # Sağ: Mesaj gönderme
        send_frame = ctk.CTkFrame(bar, fg_color="transparent")
        send_frame.pack(side="right", padx=20, pady=10)
        
        self.broadcast_entry = ctk.CTkEntry(
            send_frame,
            placeholder_text="Broadcast mesajı yazın...",
            width=300,
            height=35
        )
        self.broadcast_entry.pack(side="left", padx=5)
        
        send_btn = ctk.CTkButton(
            send_frame,
            text="📤 Gönder",
            command=self._send_broadcast,
            width=100,
            height=35,
            fg_color="#00cc66",
            hover_color="#00aa55"
        )
        send_btn.pack(side="left", padx=5)
    
    def _create_console(self):
        """Çıktı konsolu"""
        console_frame = ctk.CTkFrame(self, fg_color=("#1a1a2e", "#0a0a14"))
        console_frame.grid(row=3, column=0, sticky="nsew", padx=0, pady=0)
        
        # Konsol başlığı
        header = ctk.CTkFrame(console_frame, fg_color="transparent", height=30)
        header.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            header,
            text="📋 Çıktı Konsolu",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left")
        
        ctk.CTkButton(
            header,
            text="Temizle",
            command=self._clear_console,
            width=70,
            height=25,
            fg_color="#cc3333",
            hover_color="#aa2222"
        ).pack(side="right")
        
        # Konsol metin alanı
        self.console = ctk.CTkTextbox(
            console_frame,
            height=150,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=("#0a0a14", "#050508"),
            text_color="#00ff00"
        )
        self.console.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Broadcast mesajları için beyaz renk etiketi
        self.console._textbox.tag_configure("broadcast", foreground="#ffffff")
        
        self._log("✓ Uygulama başlatıldı. Modülleri kullanmaya başlayabilirsiniz.")
    
    def _log(self, message, is_broadcast=False):
        """Konsola mesaj yazar"""
        self.console.configure(state="normal")
        if is_broadcast:
            self.console._textbox.insert("end", f"{message}\n", "broadcast")
        else:
            self.console.insert("end", f"{message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")
    
    def _log_threadsafe(self, message):
        """Thread-safe konsol yazma"""
        self.after(0, lambda: self._log(message))
    
    def _log_broadcast_threadsafe(self, message):
        """Thread-safe broadcast mesajı yazma (beyaz renk)"""
        self.after(0, lambda: self._log(message, is_broadcast=True))
    
    def _clear_console(self):
        """Konsolu temizler"""
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")
    
    def _start_broadcast_listener(self):
        """Broadcast dinleyiciyi başlatır"""
        set_gui_callback(self._log_broadcast_threadsafe)
        start_listener_thread()
        self._log("📢 Broadcast dinleyici başlatıldı - Ağdan gelen mesajlar burada görünecek.")
    
    def _send_broadcast(self):
        """Broadcast mesajı gönderir"""
        message = self.broadcast_entry.get().strip()
        if message:
            threading.Thread(
                target=send_broadcast,
                args=(message, self._log_broadcast_threadsafe),
                daemon=True
            ).start()
            self.broadcast_entry.delete(0, "end")
    
    # ===== MODÜL ÇALIŞTIRMA FONKSİYONLARI =====
    
    def _run_device_scanner(self):
        """Device Scanner çalıştır"""
        dialog = ctk.CTkInputDialog(
            text="IP adresi veya aralığı girin:\n(Örn: 192.168.1.1-50 veya 192.168.1.)",
            title="Device Scanner"
        )
        ip = dialog.get_input()
        if ip:
            self._log(f"\n🔍 Device Scanner başlatılıyor: {ip}")
            threading.Thread(
                target=device_scanner_run,
                args=(ip, self._log_threadsafe),
                daemon=True
            ).start()
    
    def _run_port_scanner(self):
        """Port Scanner çalıştır"""
        dialog = ctk.CTkInputDialog(text="Hedef IP adresi:", title="Port Scanner - IP")
        ip = dialog.get_input()
        if not ip:
            return
        
        dialog = ctk.CTkInputDialog(text="Başlangıç portu:", title="Port Scanner - Başlangıç")
        start_port = dialog.get_input()
        if not start_port:
            return
        
        dialog = ctk.CTkInputDialog(text="Bitiş portu:", title="Port Scanner - Bitiş")
        end_port = dialog.get_input()
        if not end_port:
            return
        
        try:
            self._log(f"\n🔌 Port Scanner başlatılıyor: {ip} ({start_port}-{end_port})")
            threading.Thread(
                target=port_scanner_run,
                args=(ip, int(start_port), int(end_port), self._log_threadsafe),
                daemon=True
            ).start()
        except ValueError:
            self._log("[HATA] Geçersiz port numarası!")
    
    def _run_ft_client(self):
        """File Transfer Client - GUI penceresi aç"""
        self._log("\n📤 File Transfer Client penceresi açılıyor...")
        FileTransferClientWindow(self)
    
    def _run_ft_server(self):
        """File Transfer Server - GUI penceresi aç"""
        self._log("\n📥 File Transfer Server penceresi açılıyor...")
        FileTransferServerWindow(self)
    
    def _run_crawler(self):
        """Web Crawler çalıştır"""
        dialog = ctk.CTkInputDialog(
            text="Hedef URL'yi girin:",
            title="Web Crawler - URL"
        )
        url = dialog.get_input()
        if not url:
            return
        
        dialog = ctk.CTkInputDialog(
            text="İndirilecek dosya uzantısı (örn: pdf, jpg):",
            title="Web Crawler - Uzantı"
        )
        ext = dialog.get_input()
        if not ext:
            return
        
        self._log(f"\n🕷️ Web Crawler başlatılıyor: {url} ({ext})")
        threading.Thread(
            target=run_crawler,
            args=(url, ext, self._log_threadsafe),
            daemon=True
        ).start()
    
    def _run_wikipedia(self):
        """Wikipedia arama"""
        dialog = ctk.CTkInputDialog(
            text="Aranacak konu:",
            title="Wikipedia Arama"
        )
        topic = dialog.get_input()
        if topic:
            self._log(f"\n📚 Wikipedia'da aranıyor: {topic}")
            threading.Thread(
                target=wikipedia_run,
                args=(topic, self._log_threadsafe),
                daemon=True
            ).start()
    
    def _run_ttt_server(self):
        """Tic-Tac-Toe Server - GUI penceresi aç"""
        self._log("\n🖥️ Tic-Tac-Toe Server penceresi açılıyor...")
        TicTacToeServerWindow(self)
    
    def _run_ttt_client(self):
        """Tic-Tac-Toe Client - GUI penceresi aç"""
        self._log("\n🎯 Tic-Tac-Toe oyun penceresi açılıyor...")
        TicTacToeClientWindow(self)
    
    def _on_closing(self):
        """Uygulama kapatılırken temizlik"""
        stop_listener()
        self.destroy()


if __name__ == "__main__":
    app = NetworkToolsApp()
    app.mainloop()
