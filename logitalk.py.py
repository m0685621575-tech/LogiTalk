
import threading
import base64
import io

from socket import *
from customtkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
from random import choice


# Слова для випадкового імені користувача
adjectives = [
    "Швидкий", "Темний", "Легкий", "Сильний",
    "Вогняний", "Холодний", "Яскравий", "Мудрий",
    "Злий", "Добрий", "Глибокий", "Кольоровий",
    "Тихий", "Шалений", "Летючий", "Срібний",
    "Золотий", "Старий", "Новий", "Веселий",
    "Сумний", "Твердий", "М'який", "Різкий",
    "Блискучий", "Мрійливий", "Солодкий", "Гіркий",
    "Казковий", "Лісовий", "Морський", "Небесний",
    "Прозорий", "Зухвалий", "Спокійний", "Вірний",
    "Чистий", "Могутній", "Легендарний", "Безстрашний"
]

# Слова, з яких створюється друга частина імені
nouns = [
    "Дракон", "Лев", "Вовк", "Вогонь",
    "Ліс", "Моряк", "Шторм", "Меч",
    "Маг", "Лицар", "Фенікс", "Тигр",
    "Яструб", "Грім", "Місяць", "Зірка",
    "Кіт", "Ворон", "Мороз", "Буревій",
    "Гроза", "Кристал", "Чарівник", "Борець",
    "Король", "Принц", "Самурай", "Ніндзя",
    "Орк", "Ельф", "Гоблін", "Гладіатор",
    "Кентавр", "Русалка", "Паладин", "Сокол",
    "Орел", "Привид", "Ангел", "Вартовий"
]


class MainWindow(CTk):

    def __init__(self):
        super().__init__()

        # Налаштування головного вікна
        self.geometry("700x500")
        self.title("LogiTalk")
        self.minsize(400, 300)

        # Створюємо випадкове ім'я
        self.username = choice(adjectives) + " " + choice(nouns)

        # Тут зберігається моя аватарка
        self.avatar = None
        self.avatar_data = None

        # Тут зберігаються аватарки інших користувачів
        self.avatars = {}

        # Тут зберігаються фотографії, щоб вони не зникали
        self.avatar_photos = {}

        # Змінні для фонового зображення
        self.bg_pil_image = None
        self.bg_ctk_image = None

        self.is_show_menu = False

        # Створюємо інтерфейс
        self.create_interface()

        # Підключаємося до сервера
        self.connect_server()

        # Підлаштовуємо вікно під розмір екрана
        self.adaptive_ui()

    # Створення всіх елементів програми
    def create_interface(self):

        # Місце для фонового зображення
        self.bg_label = CTkLabel(self, text="")
        self.bg_label.place(x=0, y=0)

        # Основне поле, де показуються повідомлення
        self.chat_field = CTkTextbox(
            self,
            font=("Arial", 14, "bold"),
            state="disabled",
            fg_color=("gray90", "gray14")
        )
        self.chat_field.place(x=30, y=0)

        # Поле для написання повідомлення
        self.message_entry = CTkEntry(
            self,
            placeholder_text="Введіть повідомлення:",
            height=40
        )

        self.message_entry.bind(
            "<Return>",
            lambda event: self.send_message()
        )

        # Кнопка відправлення повідомлення
        self.send_button = CTkButton(
            self,
            text=">",
            width=50,
            height=40,
            command=self.send_message
        )

        # Бічне меню з налаштуваннями
        self.menu_frame = CTkFrame(
            self,
            width=30,
            height=500
        )
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)

        # Кнопка відкриття меню
        self.menu_button = CTkButton(
            self,
            text="▶",
            width=30,
            command=self.toggle_show_menu
        )
        self.menu_button.place(x=0, y=0)

    # Підключення до сервера
    def connect_server(self):

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)

            self.sock.connect(("localhost", 8080))

            self.connected = True

            # Повідомляємо іншим про наше підключення
            self.send_data(
                f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!"
            )

            # Запускаємо отримання повідомлень
            threading.Thread(
                target=self.recv_message,
                daemon=True
            ).start()

        except Exception as e:

            self.connected = False
            self.sock = None

            self.add_message(
                f"Не вдалося підключитися до сервера: {e}"
            )

    # Відкриття та закриття меню
    def toggle_show_menu(self):

        if self.is_show_menu:

            self.is_show_menu = False
            self.menu_frame.configure(width=30)
            self.menu_button.configure(text="▶")

            # Видаляємо старі кнопки меню
            for widget in self.menu_frame.winfo_children():
                widget.destroy()

        else:

            self.is_show_menu = True
            self.menu_frame.configure(width=200)
            self.menu_button.configure(text="◀")

            # Назва розділу
            CTkLabel(
                self.menu_frame,
                text="Мій профіль",
                font=("Arial", 18, "bold")
            ).pack(pady=15)

            # Місце для моєї аватарки
            self.avatar_label = CTkLabel(
                self.menu_frame,
                text="👤",
                width=100,
                height=100
            )
            self.avatar_label.pack(pady=10)

            self.update_avatar()

            # Кнопка зміни аватарки
            CTkButton(
                self.menu_frame,
                text="Змінити аватарку",
                command=self.choose_avatar
            ).pack(pady=5)

            # Поле для нового імені
            self.name_entry = CTkEntry(
                self.menu_frame,
                placeholder_text="Ваше ім'я"
            )
            self.name_entry.insert(0, self.username)
            self.name_entry.pack(pady=5)

            # Кнопка збереження імені
            CTkButton(
                self.menu_frame,
                text="Зберегти ім'я",
                command=self.save_name
            ).pack(pady=5)

            # Кнопка зміни фону
            CTkButton(
                self.menu_frame,
                text="Фон чату",
                command=self.choose_background
            ).pack(pady=5)

            # Кнопка видалення фону
            CTkButton(
                self.menu_frame,
                text="Прибрати фон",
                command=self.clear_background
            ).pack(pady=5)

        self.adaptive_ui_once()

    # Вибір аватарки з комп'ютера
    def choose_avatar(self):

        file_path = filedialog.askopenfilename(
            title="Оберіть аватарку",
            filetypes=[
                ("Зображення", "*.png *.jpg *.jpeg *.webp *.bmp")
            ]
        )

        if not file_path:
            return

        try:
            # Відкриваємо фотографію
            image = Image.open(file_path).convert("RGB")

            # Зменшуємо її розмір
            image.thumbnail((100, 100))

            # Перетворюємо фотографію у текст для передачі серверу
            with open(file_path, "rb") as file:
                self.avatar_data = base64.b64encode(
                    file.read()
                ).decode("utf-8")

            # Зберігаємо аватарку у себе
            self.avatars[self.username] = self.avatar_data

            # Показуємо нову фотографію
            self.update_avatar()

            # Відправляємо аватарку іншим користувачам
            self.send_data(
                f"AVATAR@{self.username}@{self.avatar_data}"
            )

            self.add_message("Ви змінили аватарку!")

        except Exception as e:

            self.add_message(
                f"Помилка завантаження аватарки: {e}"
            )

    # Оновлення моєї аватарки в меню
    def update_avatar(self):

        if not self.avatar_data:
            return

        try:
            image = Image.open(
                io.BytesIO(
                    base64.b64decode(self.avatar_data)
                )
            ).convert("RGB")

            image = image.resize((100, 100))

            self.avatar = CTkImage(
                light_image=image,
                dark_image=image,
                size=(100, 100)
            )

            if hasattr(self, "avatar_label"):
                self.avatar_label.configure(
                    image=self.avatar,
                    text=""
                )

        except Exception as e:
            print("Помилка аватарки:", e)

    # Зміна імені користувача
    def save_name(self):

        new_name = self.name_entry.get().strip()

        if not new_name:
            return

        old_name = self.username

        self.username = new_name

        # Повідомляємо про зміну імені
        self.send_data(
            f"TEXT@{old_name}@змінив(ла) ім'я на {new_name}"
        )

        # Повідомляємо сервер про нову аватарку
        if self.avatar_data:
            self.avatars[self.username] = self.avatar_data

            self.send_data(
                f"AVATAR@{self.username}@{self.avatar_data}"
            )

        self.add_message(
            f"Ви змінили ім'я на {new_name}"
        )

    # Вибір фону чату
    def choose_background(self):

        file_path = filedialog.askopenfilename(
            title="Оберіть фон чату",
            filetypes=[
                ("Зображення", "*.png *.jpg *.jpeg *.webp *.bmp")
            ]
        )

        if not file_path:
            return

        try:
            image = Image.open(file_path).convert("RGBA")

            # Трохи затемнюємо фон
            dark_overlay = Image.new(
                "RGBA",
                image.size,
                (0, 0, 0, 100)
            )

            self.bg_pil_image = Image.alpha_composite(
                image,
                dark_overlay
            ).convert("RGB")

            self.chat_field.configure(
                fg_color="transparent"
            )

            self.update_background_size()

        except Exception as e:

            self.add_message(
                f"Помилка завантаження фону: {e}"
            )

    # Видалення фонового зображення
    def clear_background(self):

        self.bg_pil_image = None
        self.bg_ctk_image = None

        self.bg_label.configure(image=None)

        self.chat_field.configure(
            fg_color=("gray90", "gray14")
        )

    # Зміна розміру фонового зображення
    def update_background_size(self):

        if self.bg_pil_image is None:
            return

        width = max(self.chat_field.winfo_width(), 1)
        height = max(self.chat_field.winfo_height(), 1)

        self.bg_ctk_image = CTkImage(
            light_image=self.bg_pil_image,
            dark_image=self.bg_pil_image,
            size=(width, height)
        )

        self.bg_label.configure(
            image=self.bg_ctk_image,
            text=""
        )

    # Підлаштування елементів під розмір вікна
    def adaptive_ui_once(self):

        menu_width = self.menu_frame.winfo_width()

        self.chat_field.place(
            x=menu_width,
            y=0
        )

        self.bg_label.place(
            x=menu_width,
            y=0
        )

        self.menu_frame.lift()
        self.menu_button.lift()

    def adaptive_ui(self):

        menu_width = self.menu_frame.winfo_width()

        window_width = self.winfo_width()
        window_height = self.winfo_height()

        chat_width = max(window_width - menu_width, 1)
        chat_height = max(window_height - 40, 1)

        # Розміщуємо поле чату
        self.chat_field.place(
            x=menu_width,
            y=0,
            width=chat_width,
            height=chat_height
        )

        # Розміщуємо фон
        self.bg_label.place(
            x=menu_width,
            y=0,
            width=chat_width,
            height=chat_height
        )

        self.menu_frame.configure(
            height=window_height
        )

        # Розміщуємо кнопку відправлення
        self.send_button.place(
            x=window_width - 50,
            y=window_height - 40
        )

        # Розміщуємо поле введення
        self.message_entry.place(
            x=menu_width,
            y=window_height - 40,
            width=max(chat_width - 50, 1)
        )

        self.menu_button.place(x=0, y=0)

        self.update_background_size()

        self.after(100, self.adaptive_ui)

    # Відображення повідомлення в чаті
    def add_message(self, text):

        self.after(
            0,
            self.show_message,
            text,
            None
        )

    # Ця функція показує повідомлення разом з аватаркою
    def show_message(self, text, username=None):

        self.chat_field.configure(state="normal")

        # Якщо користувач має аватарку, показуємо її
        if username in self.avatars:

            try:
                image = Image.open(
                    io.BytesIO(
                        base64.b64decode(self.avatars[username])
                    )
                ).convert("RGB")

                image = image.resize((28, 28))

                photo = ImageTk.PhotoImage(image)

                # Зберігаємо фотографію, щоб вона не зникла
                self.avatar_photos[username] = photo

                self.chat_field._textbox.image_create(
                    "end",
                    image=photo
                )

                self.chat_field._textbox.insert(
                    "end",
                    " "
                )

            except:
                pass

        self.chat_field.insert(
            "end",
            text + "\n"
        )

        self.chat_field.configure(state="disabled")
        self.chat_field.see("end")

    # Передача повідомлення серверу
    def send_data(self, message):

        if not self.connected:
            return

        try:
            self.sock.sendall(
                (message + "\n").encode("utf-8")
            )

        except:
            self.add_message("Не вдалося надіслати повідомлення!")

    # Відправлення звичайного повідомлення
    def send_message(self):

        message = self.message_entry.get().strip()

        if not message:
            return

        self.send_data(
            f"TEXT@{self.username}@{message}"
        )

        self.message_entry.delete(0, END)

    # Отримання повідомлень від сервера
    def recv_message(self):

        buffer = ""

        while self.connected:

            try:
                data = self.sock.recv(65536)

                if not data:
                    break

                buffer += data.decode("utf-8")

                # Розділяємо отримані повідомлення
                while "\n" in buffer:

                    line, buffer = buffer.split("\n", 1)

                    if line:
                        self.after(
                            0,
                            self.handle_line,
                            line
                        )

            except:
                break

        self.connected = False

        self.add_message(
            "З'єднання із сервером втрачено!"
        )

    # Перевірка типу отриманого повідомлення
    def handle_line(self, line):

        if not line:
            return

        parts = line.split("@", 2)

        msg_type = parts[0]

        # Звичайне текстове повідомлення
        if msg_type == "TEXT":

            if len(parts) >= 3:

                author = parts[1]
                message = parts[2]

                self.show_message(
                    f"{author}: {message}",
                    author
                )

        # Повідомлення з аватаркою
        elif msg_type == "AVATAR":

            if len(parts) >= 3:

                author = parts[1]
                image_data = parts[2]

                self.avatars[author] = image_data

                # Оновлюємо аватарку, якщо це наш профіль
                if author == self.username:
                    self.avatar_data = image_data
                    self.update_avatar()

                self.add_message(
                    f"{author} змінив(ла) аватарку!"
                )

        # Повідомлення про зображення
        elif msg_type == "IMAGE":

            if len(parts) >= 3:

                author = parts[1]
                filename = parts[2]

                self.add_message(
                    f"{author} надіслав(ла) зображення: {filename}"
                )

        else:

            self.add_message(line)

    # Закриття програми
    def close_program(self):

        self.connected = False

        try:
            if self.sock:
                self.sock.close()
        except:
            pass

        self.destroy()


# Запуск програми
win = MainWindow()

win.protocol(
    "WM_DELETE_WINDOW",
    win.close_program
)

win.mainloop()

