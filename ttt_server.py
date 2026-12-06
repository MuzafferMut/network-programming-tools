import socket
import threading
import json
import time
import logging
import os

# TTT Server için özel logger (sadece B/server_logs.txt'ye yazar)
LOG_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(LOG_DIR, "ttt_server_logs.txt")

# Kendi logger'ımızı oluştur (root logger'ı kullanma)
logger = logging.getLogger("TicTacToeServer")
logger.setLevel(logging.INFO)
logger.handlers.clear()  # Önceki handler'ları temizle

# Sadece dosyaya yaz (konsola yazmayı kaldır - main.py'de görünecek)
file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
logger.addHandler(file_handler)
logger.propagate = False  # Root logger'a iletme

IP = "0.0.0.0"
PORT = 12345


room_counter = 0
rooms = {}

threads = []
lock = threading.Lock()

class OyunOdalari:
    def __init__(self, room_id):
        self.room_id = room_id
        self.players = [None, None, None, None] # client, addr, client_name, reader
        self.board = [" "] * 9
        self.turn = 0
        self.aktif = True
        self.lock = threading.Lock()

    def close_room(self):
        with lock:
            if self.room_id in rooms:
                del rooms[self.room_id]
                logger.info(f"Oda {self.room_id} kapatıldı.")

    def client_run(self,pnum):
        reader = self.players[pnum][3]
        player_name = self.players[pnum][2]
        rival_name = self.players[1-pnum][2]
        symbol = "X" if pnum == 0 else "O"
        
        logger.info(f"Oda {self.room_id}: Oyun başlıyor - {player_name}({symbol}) vs {rival_name}")
        
        if pnum == 0:
            self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "START", "data": {"rival_name": self.players[1-pnum][2], "hamle": "X"}}) + "\n").encode())
        else:
            self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "START", "data": {"rival_name": self.players[1-pnum][2], "hamle": "O"}}) + "\n").encode())
        
        try:
            while self.aktif:
                data = reader.readline()
                if not data:
                    logger.info(f"Oda {self.room_id}: Oyuncu bağlantısı koptu.")
                    break
                move = json.loads(data)
                
                if move["version"] == "1.0":
                    if move["type"] == "MOVE":
                        if pnum == self.turn:
                            if 1 <= move["data"]["hamle"] <= 9 :
                                if self.board[int(move["data"]["hamle"])-1] == " ":
                                    hamle_no = int(move["data"]["hamle"])
                                    oyuncu_sembol = "X" if pnum == 0 else "O"
                                    oyuncu_adi = self.players[pnum][2]
                                    with self.lock:
                                        self.board[hamle_no-1] = oyuncu_sembol
                                    
                                    # Detaylı hamle logu
                                    logger.info(f"Oda {self.room_id}: HAMLE - {oyuncu_adi}({oyuncu_sembol}) -> Hücre {hamle_no}")
                                    logger.info(f"Oda {self.room_id}: Tahta durumu: {self.board}")
                                    
                                    self.tictactoe_board_print()
                                    if self.check_game_over()[0] == "yes":
                                        self.aktif = False
                                        a =self.check_game_over()[1]
                                        result= "X_WIN" if a == "X" else "O_WIN" if a == "O" else "DRAW"
                                        logger.info(f"Oda {self.room_id}: Oyun bitti. Sonuç: {result}")
                                        self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "RESULT", "data": {"result": result, "board": self.board}}) + "\n").encode())
                                        self.players[1-pnum][0].send((json.dumps({"version": "1.0", "type": "RESULT", "data": {"result": result, "board": self.board}}) + "\n").encode())
                                        
                                        self.close_room()
                                        self.players[pnum][0].close()
                                        self.players[1-pnum][0].close()
                                        break
                                    self.turn = 1-self.turn
                                    siradaki = self.players[self.turn][2]
                                    logger.info(f"Oda {self.room_id}: Sıra değişti -> {siradaki}")
                                    self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "STATE", "data": {"board": self.board, "turn": self.turn}}) + "\n").encode())
                                    self.players[1-pnum][0].send((json.dumps({"version": "1.0", "type": "STATE", "data": {"board": self.board, "turn": self.turn}}) + "\n").encode())
                                else:
                                    self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Bu hücre doludur. geçerli bir hücre numarası girin"}}) + "\n").encode())
                            else:
                                self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Geçerli bir hücre numarası girin (1-9): "}}) + "\n").encode())
                        else:
                            self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Sıra sizde değil"}}) + "\n").encode())
                    elif move["type"] == "LEAVE":
                        logger.info(f"Oda {self.room_id}: Oyuncu ayrıldı (LEAVE).")
                        self.aktif = False
                        self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "RESULT", "data": {"result": "LEAVE"}}) + "\n").encode())
                        if self.players[1-pnum]:
                            self.players[1-pnum][0].send((json.dumps({"version": "1.0", "type": "RESULT", "data": {"result": "LEAVE_ENEMY"}}) + "\n").encode())
                            self.players[1-pnum][0].close()
                        self.close_room()
                        self.players[pnum][0].close()
                        break
                    else:
                        self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Geçersiz mesaj"}}) + "\n").encode())
                else:
                    self.players[pnum][0].send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Bilinmeyen veri veya geçersiz versiyon"}}) + "\n").encode())
        except Exception as e:
            logger.error(f"Hata client_run: {e}")
            self.aktif = False
            self.close_room()
        


    def tictactoe_board_print(self):
        print(f"Oda {self.room_id} durumu:")
        for i in range(0, 9, 3):
            print(self.board[i:i+3])
        print("\n")

    def check_game_over(self):
        for i in range(0, 9, 3):
            if self.board[i] == self.board[i+1] == self.board[i+2] != " ":
                return "yes",self.board[i]
        for i in range(3):
            if self.board[i] == self.board[i+3] == self.board[i+6] != " ":
                return "yes",self.board[i]
        if self.board[0] == self.board[4] == self.board[8] != " " or self.board[2] == self.board[4] == self.board[6] != " ":
            return "yes",self.board[4]
        if " " not in self.board:
            return "yes","draw"
        return "no","continue"

def client_accept(client, addr):
    global room_counter
    reader = client.makefile('r', encoding='utf-8')
    try:
        data_line = reader.readline()
        if not data_line:
            logger.info(f"{addr}: Bağlantı veri göndermeden kapandı.")
            return
        data = json.loads(data_line)
        
        if data["version"] == "1.0":
            if data["type"] == "HELLO":
                if data["data"]["name"]:
                    client_name = data["data"]["name"]
                    client.send((json.dumps({"version": "1.0", "type": "WELCOME"}) + "\n").encode())
                    logger.info(f"{client_name} ({addr}) bağlandı. Oda seçimi bekleniyor...")
                    
                    room_line = reader.readline()
                    if not room_line:
                        logger.info(f"{client_name}: Oda seçmeden ayrıldı.")
                        return
                    room_data = json.loads(room_line)
                    
                    if room_data["version"] == "1.0":
                        if room_data["type"] == "CREATE":
                            with lock:
                                room_id = str(room_counter)
                                room_counter += 1
                                room = OyunOdalari(room_id)
                                rooms[room_id] = room
                                room.players[0] = client, addr, client_name, reader
                            client.send((json.dumps({"version": "1.0", "type": "CREATE_SUCCESS", "data": {"room_id": room_id}}) + "\n").encode())
                            logger.info(f"Oda {room_id} oluşturuldu. ({client_name}) 2. oyuncu bekleniyor...")

                            client.setblocking(False)
                            while room.players[1] is None and room.aktif:
                                time.sleep(0.3)
                                try:
                                    peek_data = client.recv(1, socket.MSG_PEEK)
                                    if len(peek_data) == 0:
                                        raise ConnectionResetError("Bağlantı kapandı")
                                except BlockingIOError:
                                    pass
                                except (ConnectionResetError, OSError) as e:
                                    logger.info(f"Oda {room_id}: {client_name} bekleme sırasında ayrıldı.")
                                    room.aktif = False
                                    room.close_room()
                                    return
                            client.setblocking(True)
                            
                            if not room.aktif:
                                return
                            
                            logger.info(f"Oda {room_id}: 2. oyuncu geldi ({room.players[1][2]}). Oyun başlıyor.")
                            room.client_run(0)
                            

                        elif room_data["type"] == "JOIN":
                            room_id = room_data["data"]["room_id"]
                            room = None
                            with lock:
                                if room_id in rooms:
                                    room = rooms[room_id]
                                    if room.players[1] is None:
                                        room.players[1] = client, addr, client_name, reader
                                        client.send((json.dumps({"version": "1.0", "type": "JOIN_SUCCESS", "data": {"room_id": room_id}}) + "\n").encode())
                                        logger.info(f"{client_name} Oda {room_id}'ye katıldı.")
                                    else:
                                        logger.warning(f"{client_name}: Oda {room_id} dolu, reddedildi.")
                                        client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Oda doludur"}}) + "\n").encode())
                                        room = None
                                else:
                                    logger.warning(f"{client_name}: Oda {room_id} bulunamadı.")
                                    client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Oda bulunamadı"}}) + "\n").encode())
                            
                            if room and room.players[1]:
                                room.client_run(1)

                        else:
                            client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Geçersiz mesaj"}}) + "\n").encode())
                    else:
                        client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Bilinmeyen data veya geçersiz versiyon"}}) + "\n").encode())
                else:
                    client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "İsimsiz oyuncu"}}) + "\n").encode())
            else:
                client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Geçersiz mesaj"}}) + "\n").encode())
        else:
            client.send((json.dumps({"version": "1.0", "type": "ERROR", "data": {"message": "Bilinmeyen data veya geçersiz versiyon"}}) + "\n").encode())

    except Exception as e:
        logger.error(f"Hata ({addr}): {e}")
    finally:
        try:
            client.close()
            reader.close()
        except:
            pass      


def server_baslat(ip=None, port=None):
    """
    ip, port: GUI'den geçilebilir, None ise varsayılan değerler kullanılır
    """
    if ip is None:
        ip = IP
    if port is None:
        port = PORT
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((ip, port))
    server.listen()
    logger.info(f"Sunucu {ip}:{port} adresiyle başlatıldı.")

    while True:
        client1, addr1 = server.accept()
        logger.info(f"Yeni bağlantı: {addr1}")
        t1 = threading.Thread(target=client_accept, args=(client1, addr1))
        t1.Daemon = True
        t1.start()
    
    for thread in threads:
        thread.close()

if __name__ == "__main__":
    server_baslat()



    






