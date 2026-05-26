"""
Релиз v1.0.0
Основные понятия сетевого программирования
Выполнил: Баранов Степан ТРПО24-1
"""

import socket
import threading
import logging
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('server.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# 1 Часть, базовый сервер и клиент

def basic_server():
    """Базовый эхо-сервер"""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', 9090))
    server_socket.listen(5)
    print("Базовый сервер запущен на порту 9090...")
    
    try:
        client_socket, client_address = server_socket.accept()
        print(f"Подключен клиент: {client_address}")
        
        while True:
            data = client_socket.recv(1024)
            if not data:
                break
            print(f"Получено: {data.decode('utf-8')}")
            client_socket.sendall(data)
            
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        client_socket.close()
        server_socket.close()


def basic_client():
    """Базовый клиент"""
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('localhost', 9090))
    
    try:
        message = input("Введите сообщение для сервера: ")
        client_socket.sendall(message.encode('utf-8'))
        response = client_socket.recv(1024)
        print(f"Ответ сервера: {response.decode('utf-8')}")
    finally:
        client_socket.close()


# Часть 2, расширение функционала клиента

def interactive_client():
    """Клиент с возможностью интерактивной отправки сообщений"""
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        client_socket.connect(('localhost', 9090))
        print("Подключено к серверу. Введите 'exit' для выхода.")
        
        while True:
            message = input("Введите сообщение: ")
            
            if message.lower() == 'exit':
                print("Завершение работы клиента...")
                break
            
            client_socket.sendall(message.encode('utf-8'))
            response = client_socket.recv(1024)
            print(f"Эхо-ответ: {response.decode('utf-8')}")
            
    except ConnectionRefusedError:
        print("Ошибка: Сервер не доступен. Убедитесь, что сервер запущен.")
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        client_socket.close()


# Часть 3, сервер с логированием и обработкой команд

def advanced_server():
    """Расширенный сервер с логированием и обработкой команд"""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', 9090))
    server_socket.listen(5)
    
    logging.info("Расширенный сервер запущен на порту 9090")
    print("Сервер запущен. Введите 'shutdown' в консоли сервера для выключения.")
    
    client_socket = None
    
    try:
        while True:
            import sys
            import select
            
            if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                command = sys.stdin.readline().strip()
                if command.lower() == 'shutdown':
                    print("Получена команда завершения работы сервера...")
                    logging.info("Сервер завершает работу по команде администратора")
                    break
            
            print("Ожидание подключения клиента...")
            client_socket, client_address = server_socket.accept()
            
            logging.info(f"Подключен клиент: {client_address}")
            print(f"Подключен клиент: {client_address}")
            
            while True:
                try:
                    data = client_socket.recv(1024)
                    if not data:
                        logging.info(f"Клиент {client_address} отключился")
                        break
                    
                    message = data.decode('utf-8')
                    logging.info(f"Сообщение от {client_address}: {message}")
                    print(f"Получено: {message}")
                    
                    if message.lower() == 'shutdown':
                        print("Клиент запросил завершение работы сервера")
                        logging.warning("Сервер завершает работу по запросу клиента")
                        break
                    
                    client_socket.sendall(data)
                    
                except ConnectionResetError:
                    logging.warning(f"Неожиданный разрыв соединения с {client_address}")
                    break
                    
    except Exception as e:
        logging.error(f"Ошибка сервера: {e}")
    finally:
        if client_socket:
            client_socket.close()
        server_socket.close()
        logging.info("Сервер остановлен")

# Упражнение 2

import socket
import threading
import time
from datetime import datetime

class MultiThreadedServer:
    """Многопоточный сервер для обслуживания нескольких клиентов"""
    
    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}
        self.running = False
        
    def handle_client(self, client_socket, client_address):
        """Обработка клиента в отдельном потоке"""
        client_id = f"{client_address[0]}:{client_address[1]}"
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Поток {threading.current_thread().name} - Клиент {client_id} подключен")
        
        try:
            while self.running:
                client_socket.settimeout(1.0)
                
                try:
                    data = client_socket.recv(1024)
                    if not data:
                        break
                    
                    message = data.decode('utf-8')
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] От {client_id}: {message}")
                    
                    response = f"Эхо: {message}"
                    client_socket.sendall(response.encode('utf-8'))
                    
                except socket.timeout:
                    continue
                except ConnectionResetError:
                    print(f"Клиент {client_id} разорвал соединение")
                    break
                    
        except Exception as e:
            print(f"Ошибка при обработке клиента {client_id}: {e}")
        finally:
            self.remove_client(client_id, client_socket)
    
    def remove_client(self, client_id, client_socket):
        """Удаление клиента из списка активных"""
        if client_id in self.clients:
            del self.clients[client_id]
        client_socket.close()
        print(f"Клиент {client_id} отключен. Активных клиентов: {len(self.clients)}")
    
    def start(self):
        """Запуск сервера"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(10)
        self.running = True
        
        print(f"Многопоточный сервер запущен на {self.host}:{self.port}")
        print("Ожидание подключений...")

        monitor_thread = threading.Thread(target=self.monitor_commands, daemon=True)
        monitor_thread.start()
        
        try:
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    client_id = f"{client_address[0]}:{client_address[1]}"
                    self.clients[client_id] = client_socket
                    
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address),
                        name=f"ClientHandler-{client_id}"
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                    print(f"Новое подключение: {client_id}. Всего клиентов: {len(self.clients)}")
                    
                except socket.timeout:
                    continue
                    
        except KeyboardInterrupt:
            print("\nПолучен сигнал остановки сервера...")
        finally:
            self.stop()
    
    def monitor_commands(self):
        """Мониторинг команд с консоли сервера"""
        while self.running:
            command = input().strip().lower()
            if command == 'status':
                print(f"Активных клиентов: {len(self.clients)}")
                for client_id in self.clients:
                    print(f"  - {client_id}")
            elif command == 'stop':
                print("Остановка сервера...")
                self.running = False
                break
    
    def stop(self):
        """Остановка сервера"""
        print("Остановка сервера и закрытие всех соединений...")
        self.running = False
        
        for client_socket in self.clients.values():
            try:
                client_socket.close()
            except:
                pass
        self.clients.clear()
        
        if self.server_socket:
            self.server_socket.close()
        
        print("Сервер остановлен")


class TestClient:
    """Клиент для тестирования многопоточного сервера"""
    
    def __init__(self, client_id, host='localhost', port=9090):
        self.client_id = client_id
        self.host = host
        self.port = port
        
    def run(self):
        """Запуск клиента"""
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((self.host, self.port))
            
            messages = [
                f"Привет от клиента {self.client_id}!",
                f"Сообщение #{self.client_id}.1",
                f"Сообщение #{self.client_id}.2",
                "exit"
            ]
            
            for message in messages:
                client_socket.sendall(message.encode('utf-8'))
                response = client_socket.recv(1024)
                print(f"Клиент {self.client_id} получил: {response.decode('utf-8')}")
                time.sleep(0.5)
                
            client_socket.close()
            
        except Exception as e:
            print(f"Клиент {self.client_id} ошибка: {e}")


def test_multi_threaded():
    """Тестирование многопоточного сервера"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'server':
        server = MultiThreadedServer()
        server.start()
    else:
        import threading
        clients = [TestClient(i) for i in range(3)]
        threads = [threading.Thread(target=c.run) for c in clients]
        
        for t in threads:
            t.start()
        for t in threads:
            t.join()

# Упражнения 3 и 4 сделаны в итоговой работе lab8

# Упражнение 5

import socket
import time
from datetime import datetime

class UDPServer:
    """UDP сервер"""
    
    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        self.clients = set()
    
    def start(self):
        """Запуск UDP сервера"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind((self.host, self.port))
        self.running = True
        
        print(f"UDP сервер запущен на {self.host}:{self.port}")
        print("Ожидание сообщений... (введите 'stop' в консоли для остановки)")
        
        import sys
        import select
        
        try:
            while self.running:
                if sys.stdin in select.select([sys.stdin], [], [], 0.1)[0]:
                    command = sys.stdin.readline().strip()
                    if command.lower() == 'stop':
                        print("Остановка сервера...")
                        break
                    elif command.lower() == 'status':
                        print(f"Активных клиентов (недавние отправители): {len(self.clients)}")
                        for client in self.clients:
                            print(f"  - {client}")
                
                try:
                    self.socket.settimeout(0.1)
                    data, client_address = self.socket.recvfrom(4096)
                    
                    self.clients.add(client_address)
                    
                    message = data.decode('utf-8')
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"[{timestamp}] От {client_address}: {message}")
                    
                    if message.lower() == 'exit':
                        response = "Соединение закрыто"
                        print(f"Клиент {client_address} запросил отключение")
                    elif message.lower() == 'status':
                        response = f"Сервер работает, обработано {len(self.clients)} клиентов"
                    else:
                        response = f"Эхо: {message}"
                    
                    self.socket.sendto(response.encode('utf-8'), client_address)
                    
                except socket.timeout:
                    continue
                    
        except KeyboardInterrupt:
            print("\nПолучен сигнал остановки...")
        finally:
            self.stop()
    
    def stop(self):
        """Остановка UDP сервера"""
        self.running = False
        if self.socket:
            self.socket.close()
        print("UDP сервер остановлен")


class UDPClient:
    """UDP клиент с интерактивным вводом"""
    
    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port
        self.socket = None
    
    def start(self):
        """Запуск UDP клиента"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server_address = (self.host, self.port)
        
        print(f"UDP клиент запущен (сервер: {self.host}:{self.port})")
        print("Введите сообщения для отправки. 'exit' - завершить работу")
        print("Доступные команды: 'status', 'help'")
        
        try:
            self.socket.settimeout(2.0)
            
            while True:
                message = input("Сообщение: ").strip()
                
                if not message:
                    continue

                self.socket.sendto(message.encode('utf-8'), server_address)
                
                if message.lower() == 'exit':
                    print("Завершение работы клиента...")
                    break

                try:
                    response, server = self.socket.recvfrom(4096)
                    print(f"Ответ от сервера: {response.decode('utf-8')}")
                except socket.timeout:
                    print("Таймаут: сервер не ответил")
                    
        except ConnectionRefusedError:
            print("Ошибка: Сервер не доступен")
        except KeyboardInterrupt:
            print("\nПрерывание работы клиента")
        finally:
            self.socket.close()

# Упражнение 6

import selectors
import socket
import sys
from datetime import datetime

class SelectorServer:
    """Сервер с использованием селекторов для мультиплексирования I/O"""
    
    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port
        self.selector = selectors.DefaultSelector()
        self.server_socket = None
        self.running = False
        
    def accept_connection(self, server_socket):
        """Принятие нового соединения"""
        try:
            client_socket, client_address = server_socket.accept()
            client_socket.setblocking(False)
            print(f"Подключен клиент: {client_address}")
            
            self.selector.register(
                client_socket, 
                selectors.EVENT_READ, 
                self.handle_client
            )
        except Exception as e:
            print(f"Ошибка при принятии соединения: {e}")
    
    def handle_client(self, client_socket):
        """Обработка данных от клиента"""
        try:
            data = client_socket.recv(1024)
            
            if data:
                message = data.decode('utf-8')
                print(f"Получено: {message}")
                
                if message.lower() == 'shutdown':
                    print("Получена команда завершения работы сервера")
                    self.running = False
                    return
                
                response = f"Эхо: {message}"
                client_socket.sendall(response.encode('utf-8'))
            else:
                print(f"Клиент {client_socket.getpeername()} отключился")
                self.selector.unregister(client_socket)
                client_socket.close()
                
        except ConnectionResetError:
            print(f"Клиент неожиданно разорвал соединение")
            self.selector.unregister(client_socket)
            client_socket.close()
        except Exception as e:
            print(f"Ошибка при обработке клиента: {e}")
            self.selector.unregister(client_socket)
            client_socket.close()
    
    def start(self):
        """Запуск сервера"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(100)
        self.server_socket.setblocking(False)

        self.selector.register(
            self.server_socket, 
            selectors.EVENT_READ, 
            self.accept_connection
        )
        
        self.running = True
        print(f"Сервер с селекторами запущен на {self.host}:{self.port}")
        print("Ожидание соединений... (нажмите Ctrl+C для остановки)")

        import threading
        monitor_thread = threading.Thread(target=self.monitor_console, daemon=True)
        monitor_thread.start()
        
        try:
            while self.running:
                events = self.selector.select(timeout=1)
                
                if not events:
                    continue
                
                for key, mask in events:
                    callback = key.data
                    callback(key.fileobj)
                    
        except KeyboardInterrupt:
            print("\nОстановка сервера...")
        finally:
            self.stop()
    
    def monitor_console(self):
        """Мониторинг команд с консоли"""
        while self.running:
            try:
                import sys
                import select
                
                if sys.stdin in select.select([sys.stdin], [], [], 1)[0]:
                    command = sys.stdin.readline().strip()
                    
                    if command.lower() == 'stop':
                        print("Остановка сервера...")
                        self.running = False
                        break
                    elif command.lower() == 'status':
                        registered = len(self.selector.get_map())
                        print(f"Активных соединений: {registered - 1}")
            except:
                pass
    
    def stop(self):
        """Остановка сервера и закрытие всех соединений"""
        self.running = False

        for key in self.selector.get_map().values():
            try:
                key.fileobj.close()
            except:
                pass
        
        self.selector.close()
        print("Сервер остановлен")


class SelectorClient:
    """Клиент для тестирования сервера с селекторами"""
    
    def __init__(self, client_id=1, host='localhost', port=9090):
        self.client_id = client_id
        self.host = host
        self.port = port
        
    def run(self):
        """Запуск клиента"""
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        try:
            client_socket.connect((self.host, self.port))
            print(f"Клиент {self.client_id} подключен к серверу")
            
            messages = [
                f"Привет! Я клиент {self.client_id}",
                f"Сообщение номер 1 от клиента {self.client_id}",
                f"Сообщение номер 2 от клиента {self.client_id}",
                "exit"
            ]
            
            import time
            for message in messages:
                if message == "exit":
                    client_socket.sendall(message.encode('utf-8'))
                    break
                
                client_socket.sendall(message.encode('utf-8'))
                response = client_socket.recv(1024)
                print(f"Клиент {self.client_id} получил: {response.decode('utf-8')}")
                time.sleep(1)
                
        except Exception as e:
            print(f"Клиент {self.client_id} ошибка: {e}")
        finally:
            client_socket.close()
            print(f"Клиент {self.client_id} завершил работу")