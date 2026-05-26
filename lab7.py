"""
Релиз v1.1.0
Основные понятия сетевого программирования
Выполнил: Баранов Степан ТРПО24-1
"""

import socket
import threading
import time
from datetime import datetime


# Упражнение 1, базовый сервер и клиент

class BasicServer:
    """Базовый TCP сервер"""

    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port
        self.server_socket = None

    def start(self):
        """Запуск сервера"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)

        print(f"╔{'=' * 50}╗")
        print(f"║     TCP сервер запущен          ║")
        print(f"╚{'=' * 50}╝")
        print(f"  Хост: {self.host}")
        print(f"  Порт: {self.port}")
        print(f"  Время: {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'-' * 50}")

        try:
            client_socket, client_addr = self.server_socket.accept()
            print(f"\n[✓] Клиент подключен: {client_addr}")

            data = client_socket.recv(1024)
            if data:
                message = data.decode('utf-8')
                print(f"[↓] Получено: {message}")

                client_socket.sendall(data)
                print(f"[↑] Отправлено эхо: {message}")

            client_socket.close()
            print(f"Клиент отключен")

        except Exception as e:
            print(f"Ошибка: {e}")
        finally:
            self.server_socket.close()


class BasicClient:
    """Базовый TCP клиент"""

    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port

    def send_message(self, message="Привет, сервер!"):
        """Отправка сообщения серверу"""
        print(f"╔{'=' * 50}╗")
        print(f"║     TCP клиент запущен          ║")
        print(f"╚{'=' * 50}╝")

        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            print(f"Подключение к {self.host}:{self.port}...")

            client_socket.connect((self.host, self.port))
            print(f"Подключено!")

            print(f"Отправка: {message}")
            client_socket.sendall(message.encode('utf-8'))

            response = client_socket.recv(1024)
            print(f"Ответ: {response.decode('utf-8')}")

            client_socket.close()
            print(f"Соединение закрыто")

        except ConnectionRefusedError:
            print(f"Ошибка: Сервер не запущен!")
        except Exception as e:
            print(f"Ошибка: {e}")


class InteractiveClient:
    """Интерактивный клиент для упражнения 1"""

    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port

    def start(self):
        """Запуск интерактивного клиента"""
        print(f"╔{'=' * 50}╗")
        print(f"║  Интерактивный клиент         ║")
        print(f"╚{'=' * 50}╝")

        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect((self.host, self.port))
            print(f"Подключено к серверу!")
            print(f"Введите 'exit' для выхода\n")

            while True:
                message = input("Ваше сообщение: ")

                if message.lower() == 'exit':
                    print("Завершение работы...")
                    break

                client.sendall(message.encode('utf-8'))
                response = client.recv(1024)
                print(f"Ответ сервера: {response.decode('utf-8')}\n")

            client.close()

        except ConnectionRefusedError:
            print(f"Ошибка: Сервер не запущен!")
        except Exception as e:
            print(f"Ошибка: {e}")


# Упражнение 2, многопоточный сервер

class MultiThreadedServer:
    """Многопоточный сервер"""

    def __init__(self, host='localhost', port=9090):
        self.host = host
        self.port = port
        self.clients = []
        self.running = False

    def handle_client(self, client_socket, client_addr):
        """Обработка клиента в отдельном потоке"""
        client_id = f"{client_addr[0]}:{client_addr[1]}"
        print(f"[Поток {threading.current_thread().name}] Клиент {client_id} подключен")

        try:
            while self.running:
                data = client_socket.recv(1024)
                if not data:
                    break

                message = data.decode('utf-8')
                print(f"[{client_id}] {message}")

                client_socket.sendall(data)

        except Exception as e:
            print(f"Ошибка: {e}")
        finally:
            self.clients.remove(client_socket)
            client_socket.close()
            print(f"Клиент {client_id} отключен")

    def start(self):
        """Запуск сервера"""
        self.running = True
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(10)

        print(f"╔{'=' * 50}╗")
        print(f"║  Многопоточный сервер         ║")
        print(f"╚{'=' * 50}╝")
        print(f"  Хост: {self.host}")
        print(f"  Порт: {self.port}")
        print(f"  Статус: Ожидание клиентов...")
        print(f"{'-' * 50}")

        try:
            while self.running:
                client_socket, client_addr = server_socket.accept()
                self.clients.append(client_socket)

                thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_addr)
                )
                thread.daemon = True
                thread.start()

                print(f"[✓] Новый клиент: {client_addr}. Всего: {len(self.clients)}")

        except KeyboardInterrupt:
            print("\nОстановка сервера...")
        finally:
            self.running = False
            server_socket.close()


# Упражнение 5, UDP сервер и клиент

class UDPServer:
    """UDP сервер"""

    def __init__(self, host='localhost', port=9091):
        self.host = host
        self.port = port

    def start(self):
        """Запуск UDP сервера"""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server_socket.bind((self.host, self.port))

        print(f"╔{'=' * 50}╗")
        print(f"║      UDP сервер запущен        ║")
        print(f"╚{'=' * 50}╝")
        print(f"  Хост: {self.host}")
        print(f"  Порт: {self.port}")
        print(f"{'-' * 50}")

        try:
            while True:
                data, client_addr = server_socket.recvfrom(4096)
                message = data.decode('utf-8')

                print(f"[↓] От {client_addr}: {message}")

                if message == '/quit':
                    print("Завершение работы сервера...")
                    break

                response = f"Эхо: {message}"
                server_socket.sendto(response.encode('utf-8'), client_addr)
                print(f"Отправлено: {response}")

        except Exception as e:
            print(f"Ошибка: {e}")
        finally:
            server_socket.close()


class UDPClient:
    """UDP клиент"""

    def __init__(self, host='localhost', port=9091):
        self.host = host
        self.port = port

    def start(self):
        """Запуск UDP клиента"""
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        client_socket.settimeout(2)

        print(f"╔{'=' * 50}╗")
        print(f"║      UDP клиент запущен        ║")
        print(f"╚{'=' * 50}╝")
        print(f"  Сервер: {self.host}:{self.port}")
        print(f"  Введите '/quit' для выхода")
        print(f"{'-' * 50}")

        try:
            while True:
                message = input("Сообщение: ")

                if message == '/quit':
                    client_socket.sendto(message.encode('utf-8'), (self.host, self.port))
                    break

                client_socket.sendto(message.encode('utf-8'), (self.host, self.port))

                try:
                    response, _ = client_socket.recvfrom(4096)
                    print(f"Ответ: {response.decode('utf-8')}\n")
                except socket.timeout:
                    print("Таймаут: сервер не ответил\n")

        except Exception as e:
            print(f"Ошибка: {e}")
        finally:
            client_socket.close()


# Упражнение 6, сервер с селекторами

import selectors


class SelectorServer:
    """Сервер с использованием селекторов"""

    def __init__(self, host='localhost', port=9092):
        self.host = host
        self.port = port
        self.selector = selectors.DefaultSelector()

    def accept(self, sock):
        """Принятие нового соединения"""
        client_sock, client_addr = sock.accept()
        client_sock.setblocking(False)
        print(f"Клиент подключен: {client_addr}")
        self.selector.register(client_sock, selectors.EVENT_READ, self.read)

    def read(self, sock):
        """Чтение данных"""
        try:
            data = sock.recv(1024)
            if data:
                message = data.decode('utf-8')
                print(f"Получено: {message}")
                sock.sendall(data)
                print(f"Отправлено эхо")
            else:
                print(f"Клиент отключился")
                self.selector.unregister(sock)
                sock.close()
        except:
            self.selector.unregister(sock)
            sock.close()

    def start(self):
        """Запуск сервера"""
        server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((self.host, self.port))
        server_sock.listen(100)
        server_sock.setblocking(False)

        self.selector.register(server_sock, selectors.EVENT_READ, self.accept)

        print(f"╔{'=' * 50}╗")
        print(f"║  Сервер с селекторами         ║")
        print(f"╚{'=' * 50}╝")
        print(f"  Хост: {self.host}")
        print(f"  Порт: {self.port}")
        print(f"{'-' * 50}")

        try:
            while True:
                events = self.selector.select(timeout=1)
                for key, _ in events:
                    callback = key.data
                    callback(key.fileobj)
        except KeyboardInterrupt:
            print("\nОстановка сервера...")
        finally:
            self.selector.close()
            server_sock.close()


# Меню для PyCharm

def show_menu():
    """Показать меню выбора"""
    print("=" * 50)
    print("\nВыберите режим работы:")
    print("-" * 50)
    print("1. Базовый TCP сервер")
    print("2. Базовый TCP клиент")
    print("3. Интерактивный клиент (Упр.1)")
    print("4. Многопоточный сервер (Упр.2)")
    print("5. UDP сервер (Упр.5)")
    print("6. UDP клиент (Упр.5)")
    print("7. Сервер с селекторами (Упр.6)")
    print("0. Выход")
    print("-" * 50)


def main():
    """Главная функция"""
    while True:
        show_menu()
        choice = input("\nВаш выбор: ")

        if choice == '1':
            print("\n" + "=" * 50)
            print("Запуск TCP сервера")
            print("=" * 50)
            server = BasicServer()
            server.start()

        elif choice == '2':
            print("\n" + "=" * 50)
            print("Запуск TCP клиента")
            print("=" * 50)
            message = input("Введите сообщение (Enter для стандартного): ")
            if not message:
                message = "Привет, сервер!"
            client = BasicClient()
            client.send_message(message)

        elif choice == '3':
            print("\n" + "=" * 50)
            print("Запуск интерактивного клиента")
            print("=" * 50)
            client = InteractiveClient()
            client.start()

        elif choice == '4':
            print("\n" + "=" * 50)
            print("Запуск многопоточного сервера")
            print("=" * 50)
            server = MultiThreadedServer()
            server.start()

        elif choice == '5':
            print("\n" + "=" * 50)
            print("Запуск UDP сервера")
            print("=" * 50)
            server = UDPServer()
            server.start()

        elif choice == '6':
            print("\n" + "=" * 50)
            print("Запуск UDP клиента")
            print("=" * 50)
            client = UDPClient()
            client.start()

        elif choice == '7':
            print("\n" + "=" * 50)
            print("Запуск сервера с селекторами")
            print("=" * 50)
            server = SelectorServer()
            server.start()

        elif choice == '0':
            print("\nДо свидания")
            break

        else:
            print("\nНеверный выбор. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()