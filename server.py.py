
import threading
from socket import *


# Тут зберігаються всі підключені користувачі
clients = []

# Допомагає безпечно працювати зі списком користувачів
lock = threading.Lock()


# Ця функція надсилає повідомлення всім користувачам
def send_all(message):
    with lock:
        for client in clients[:]:
            try:
                client.sendall(message)
            except:
                clients.remove(client)
                client.close()


# Ця функція працює з кожним користувачем окремо
def handle_client(client):

    buffer = ""

    while True:
        try:
            # Отримуємо дані від користувача
            data = client.recv(65536)

            if not data:
                break

            buffer += data.decode("utf-8")

            # Перевіряємо, чи отримали повне повідомлення
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)

                if line:
                    print("Отримано:", line)

                    # Передаємо повідомлення всім учасникам
                    send_all((line + "\n").encode("utf-8"))

        except:
            break

    # Видаляємо користувача після відключення
    with lock:
        if client in clients:
            clients.remove(client)

    client.close()
    print("Користувач відключився")


# Створюємо сервер
server = socket(AF_INET, SOCK_STREAM)

server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

server.bind(("localhost", 8080))
server.listen()

print("Сервер LogiTalk запущено!")

# Сервер постійно чекає на нових користувачів
while True:

    client, address = server.accept()

    with lock:
        clients.append(client)

    print("Новий користувач:", address)

    # Для кожного користувача створюється окремий потік
    threading.Thread(
        target=handle_client,
        args=(client,),
        daemon=True
    ).start()

