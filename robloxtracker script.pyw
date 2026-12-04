import urllib.request
import json
import time
import threading
import customtkinter as ctk
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- СЛОВАРИ ДЛЯ ПЕРЕВОДА (i18n) ---
LANGUAGES = {
    "RU": {
        "title": "ROBLOX TRACKER",
        "loading": "Загрузка...",
        "search": "Поиск...",
        "enter_id": "Введите ID игрока...",
        "change_btn": "Сменить",
        "status_loading": "Подключение...",
        "status_profile": "Загрузка профиля...",
        "playing": "Играет в:\n{}",
        "main_menu": "В главном меню сайта",
        "studio": "В Roblox Studio",
        "offline": "Оффлайн или статус скрыт",
        "net_error": "Ошибка подключения",
        "last_update": "Последнее изменение: {}",
        "exit_btn": "Завершить работу",
        "hint": "💡 Чтобы приложение показывало игру, надо зайти в:\nНастройки → Приватность и конфиденциальность →\nПриватные сервера и видимость → Видимость →\nПоказать конкретную игру → Все",
        "error_id": "ID должен состоять только из цифр!",
        "unknown_user": "Неизвестный ({})",
        "unknown_game": "Неизвестная игра",
        "game_id": "Игра (ID: {})"
    },
    "EN": {
        "title": "ROBLOX TRACKER",
        "loading": "Loading...",
        "search": "Searching...",
        "enter_id": "Enter player ID...",
        "change_btn": "Change",
        "status_loading": "Connecting...",
        "status_profile": "Loading profile...",
        "playing": "Playing:\n{}",
        "main_menu": "In website main menu",
        "studio": "In Roblox Studio",
        "offline": "Offline or status hidden",
        "net_error": "Connection error",
        "last_update": "Last update: {}",
        "exit_btn": "Exit Application",
        "hint": "💡 For the app to show the game, go to:\nSettings → Privacy & Confidentiality →\nPrivate servers & visibility → Visibility →\nWho can see my game activity → Everyone",
        "error_id": "ID must contain only numbers!",
        "unknown_user": "Unknown ({})",
        "unknown_game": "Unknown game",
        "game_id": "Game (ID: {})"
    }
}

class RobloxTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Настройки окна ---
        self.title("Roblox Status Tracker Pro")
        self.geometry("520x630") # Сделали окно выше, чтобы влезла подсказка
        self.resizable(False, False)
        self.configure(fg_color="#0f0b17") 

        self.current_user_id = 2422870346
        self.last_status_text = ""
        self.running = True
        self.game_cache = {}
        self.username_cache = {}
        
        # Язык по умолчанию
        self.current_lang = "RU"

        # --- Основная панель ---
        self.card = ctk.CTkFrame(
            self, corner_radius=20, fg_color="#171123", border_width=2, border_color="#8a2be2"
        )
        self.card.pack(pady=15, padx=25, fill="both", expand=True)

        # Верхняя панель (Заголовок и переключатель языка)
        self.top_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.top_frame.pack(fill="x", padx=20, pady=(15, 0))

        self.title_label = ctk.CTkLabel(
            self.top_frame, text="ROBLOX TRACKER", font=("Segoe UI", 20, "bold"), text_color="#d8b4e2" 
        )
        self.title_label.pack(side="left")

        self.lang_menu = ctk.CTkOptionMenu(
            self.top_frame, values=["RU", "EN"], width=60, 
            fg_color="#8a2be2", button_color="#5a3b7e", button_hover_color="#9b4dff",
            command=self.change_language
        )
        self.lang_menu.pack(side="right")

        # НИКНЕЙМ ИГРОКА
        self.name_label = ctk.CTkLabel(
            self.card, text="", font=("Segoe UI", 18, "bold"), text_color="#00e676"
        )
        self.name_label.pack(pady=(5, 10))

        # --- Блок смены ID ---
        self.id_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.id_frame.pack(pady=(0, 15), padx=20, fill="x")

        self.entry_id = ctk.CTkEntry(
            self.id_frame, width=200, font=("Segoe UI", 12), fg_color="#22182e", border_color="#5a3b7e"
        )
        self.entry_id.pack(side="left", padx=(0, 10), expand=True, fill="x")
        self.entry_id.insert(0, str(self.current_user_id))

        self.btn_change = ctk.CTkButton(
            self.id_frame, width=80, font=("Segoe UI", 12, "bold"),
            fg_color="#8a2be2", hover_color="#9b4dff", command=self.change_user
        )
        self.btn_change.pack(side="right")

        # --- Экран статуса ---
        self.status_frame = ctk.CTkFrame(
            self.card, corner_radius=15, fg_color="#22182e", border_width=1, border_color="#5a3b7e" 
        )
        self.status_frame.pack(pady=10, padx=20, fill="x")

        self.icon_label = ctk.CTkLabel(self.status_frame, text="⏳", font=("Segoe UI Emoji", 35))
        self.icon_label.pack(pady=(15, 0))

        self.status_label = ctk.CTkLabel(
            self.status_frame, text="", font=("Segoe UI", 16, "bold"), 
            text_color="#ffffff", wraplength=400
        )
        self.status_label.pack(pady=5, padx=10)

        self.update_label = ctk.CTkLabel(
            self.status_frame, text="", font=("Segoe UI", 11), text_color="#6b5b7b"
        )
        self.update_label.pack(pady=(0, 10))

        # --- Блок подсказки (внизу) ---
        self.hint_label = ctk.CTkLabel(
            self.card, text="", font=("Segoe UI", 11), text_color="#7a6b8c", 
            justify="center", wraplength=420
        )
        self.hint_label.pack(pady=(10, 5), padx=10)

        # Кнопка выхода
        self.exit_btn = ctk.CTkButton(
            self.card, font=("Segoe UI", 13, "bold"),
            fg_color="#e63946", hover_color="#d62828", corner_radius=10, command=self.stop_app
        )
        self.exit_btn.pack(pady=(10, 15), ipadx=20, ipady=5)

        # Применяем язык при запуске
        self.update_language_ui()

        # Запуск потоков
        self.thread = threading.Thread(target=self.track_loop, daemon=True)
        self.thread.start()

    def change_language(self, lang_code):
        self.current_lang = lang_code
        self.update_language_ui()
        # Перерисовываем статус, если он уже есть
        if self.last_status_text:
            self.check_status()

    def update_language_ui(self):
        t = LANGUAGES[self.current_lang]
        self.title(t["title"])
        self.entry_id.configure(placeholder_text=t["enter_id"])
        self.btn_change.configure(text=t["change_btn"])
        self.exit_btn.configure(text=t["exit_btn"])
        self.hint_label.configure(text=t["hint"])
        
        # Переводим текущие надписи
        if not self.last_status_text:
            self.name_label.configure(text=t["loading"])
            self.status_label.configure(text=t["status_loading"])

    def get_username(self, user_id):
        if user_id in self.username_cache:
            return self.username_cache[user_id]
        
        url = f"https://users.roblox.com/v1/users/{user_id}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                username = data.get("name", LANGUAGES[self.current_lang]["unknown_user"].format(user_id))
                self.username_cache[user_id] = username
                return username
        except:
            return LANGUAGES[self.current_lang]["unknown_user"].format(user_id)

    def change_user(self):
        new_id = self.entry_id.get().strip()
        if not new_id.isdigit():
            messagebox.showerror("Error", LANGUAGES[self.current_lang]["error_id"])
            return
            
        self.current_user_id = int(new_id)
        self.last_status_text = ""
        
        t = LANGUAGES[self.current_lang]
        self.name_label.configure(text=t["search"], text_color="#d8b4e2")
        self.status_label.configure(text=t["status_profile"], text_color="#ffffff")
        self.icon_label.configure(text="⏳")

    def get_game_name(self, place_id):
        t = LANGUAGES[self.current_lang]
        if not place_id:
            return t["unknown_game"]
        if place_id in self.game_cache:
            return self.game_cache[place_id]
            
        try:
            url_universe = f"https://apis.roblox.com/universes/v1/places/{place_id}/universe"
            req_u = urllib.request.Request(url_universe, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req_u, timeout=5) as resp_u:
                data_u = json.loads(resp_u.read().decode())
                universe_id = data_u["universeId"]
            
            url_game = f"https://games.roblox.com/v1/games?universeIds={universe_id}"
            req_g = urllib.request.Request(url_game, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req_g, timeout=5) as resp_g:
                data_g = json.loads(resp_g.read().decode())
                if data_g["data"]:
                    game_name = data_g["data"][0]["name"]
                    self.game_cache[place_id] = game_name
                    return game_name
        except:
            pass
        return t["game_id"].format(place_id)

    def check_status(self):
        t = LANGUAGES[self.current_lang]
        
        if self.last_status_text == "": 
            username = self.get_username(self.current_user_id)
            self.after(0, lambda: self.name_label.configure(text=username, text_color="#00d2ff"))

        url = "https://presence.roblox.com/v1/presence/users"
        payload = json.dumps({"userIds": [self.current_user_id]}).encode('utf-8')
        headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}

        try:
            req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                presence = data["userPresences"][0]
                status_type = presence["userPresenceType"]
                current_time = time.strftime("%H:%M")
                
                if status_type == 2:
                    place_id = presence.get('placeId')
                    game_name = self.get_game_name(place_id)
                    current_status_text = t["playing"].format(game_name)
                    icon = "🎮"
                    color = "#00e676" 
                elif status_type == 1:
                    current_status_text = t["main_menu"]
                    icon = "🌐"
                    color = "#ffb300"
                elif status_type == 3:
                    current_status_text = t["studio"]
                    icon = "🛠️"
                    color = "#00d2ff"
                else:
                    current_status_text = t["offline"]
                    icon = "💤"
                    color = "#9e9e9e"
                    
                if current_status_text != self.last_status_text:
                    self.last_status_text = current_status_text
                    self.after(0, self.update_ui, current_status_text, color, current_time, icon)
                    
        except Exception:
            if "NetError" not in self.last_status_text:
                self.last_status_text = "NetError"
                self.after(0, self.update_ui, t["net_error"], "#ff4d4d", time.strftime("%H:%M"), "❌")

    def update_ui(self, text, color, time_str, icon):
        self.status_label.configure(text=text, text_color=color)
        self.update_label.configure(text=LANGUAGES[self.current_lang]["last_update"].format(time_str))
        self.icon_label.configure(text=icon)

    def track_loop(self):
        while self.running:
            self.check_status()
            for _ in range(10):
                if not self.running: break
                time.sleep(1)

    def stop_app(self):
        self.running = False
        self.destroy()

if __name__ == "__main__":
    app = RobloxTrackerApp()
    app.mainloop()
