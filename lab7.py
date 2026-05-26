"""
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

