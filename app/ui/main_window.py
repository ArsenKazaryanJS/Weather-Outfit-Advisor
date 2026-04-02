# Главное окно приложения (GUI на customtkinter).
# Поле ввода города, кнопка запроса, область вывода результата.

import threading
import customtkinter as ctk
from app.config import DEFAULT_CITY
from app.agent.chain import run_agent


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        # Настройки окна
        self.title("Weather & Outfit Advisor")
        self.geometry("750x620")
        self.minsize(600, 500)

        # Тёмная тема
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Флаг: запрос уже выполняется (защита от двойного нажатия)
        self._running = False

        self._build_ui()

        # Фокус на поле ввода при старте, чтобы Enter работал сразу
        self.city_entry.focus_set()

    def _build_ui(self):
        """Создать все элементы интерфейса."""

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Заголовок ---
        header = ctk.CTkLabel(
            self,
            text="Weather & Outfit Advisor",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        header.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- Панель ввода (город + кнопка) ---
        input_frame = ctk.CTkFrame(self)
        input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        input_frame.grid_columnconfigure(1, weight=1)

        # Надпись "City:"
        city_label = ctk.CTkLabel(input_frame, text="City:", font=ctk.CTkFont(size=14))
        city_label.grid(row=0, column=0, padx=(15, 5), pady=15)

        # Поле ввода города
        self.city_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Enter city name...",
            font=ctk.CTkFont(size=14),
            height=38,
        )
        self.city_entry.grid(row=0, column=1, padx=5, pady=15, sticky="ew")
        self.city_entry.insert(0, DEFAULT_CITY)
        self.city_entry.bind("<Return>", lambda e: self._on_submit())

        # Кнопка "Get Advice"
        self.submit_btn = ctk.CTkButton(
            input_frame,
            text="Get Advice",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=38,
            command=self._on_submit,
        )
        self.submit_btn.grid(row=0, column=2, padx=5, pady=15)

        # Кнопка "Reset"
        self.reset_btn = ctk.CTkButton(
            input_frame,
            text="Reset",
            font=ctk.CTkFont(size=14),
            width=80,
            height=38,
            fg_color="gray30",
            hover_color="gray40",
            command=self._on_reset,
        )
        self.reset_btn.grid(row=0, column=3, padx=(5, 15), pady=15)

        # --- Статус (показывается пока идёт запрос) ---
        self.status_label = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=13), text_color="gray",
        )
        self.status_label.grid(row=3, column=0, padx=20, pady=(0, 5))

        # --- Текстовое поле для результата ---
        self.result_box = ctk.CTkTextbox(
            self, font=ctk.CTkFont(size=14), wrap="word", state="disabled",
        )
        self.result_box.grid(row=2, column=0, padx=20, pady=(5, 20), sticky="nsew")

    # --- Логика запроса ---

    def _on_submit(self):
        """Обработка нажатия кнопки / Enter."""

        # Если уже идёт запрос — игнорируем
        if self._running:
            return

        city = self.city_entry.get().strip()
        if not city:
            self._show_result("Please enter a city name.")
            return

        # Блокируем кнопку и запускаем запрос в отдельном потоке
        self._running = True
        self.submit_btn.configure(state="disabled")
        self.status_label.configure(text="Fetching weather and generating advice...")
        self._show_result("")

        thread = threading.Thread(target=self._run_in_background, args=(city,), daemon=True)
        thread.start()

    def _run_in_background(self, city: str):
        """Выполняется в фоновом потоке, чтобы UI не зависал."""
        try:
            result = run_agent(city)
            self.after(0, self._on_success, result)
        except Exception as e:
            self.after(0, self._on_error, str(e))

    def _on_success(self, text: str):
        """Показать результат и разблокировать кнопку."""
        self._running = False
        self._show_result(text)
        self.submit_btn.configure(state="normal")
        self.status_label.configure(text="")

    def _on_error(self, error: str):
        """Показать ошибку и разблокировать кнопку."""
        self._running = False
        self._show_result(f"⚠️ {self._friendly_error(error)}")
        self.submit_btn.configure(state="normal")
        self.status_label.configure(text="")

    def _on_reset(self):
        """Сбросить поле ввода и результат к начальному состоянию."""
        if self._running:
            return
        self.city_entry.delete(0, "end")
        self.city_entry.insert(0, DEFAULT_CITY)
        self._show_result("")
        self.status_label.configure(text="")
        self.city_entry.focus_set()

    def _show_result(self, text: str):
        """Вывести текст в поле результата."""
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", text)
        self.result_box.configure(state="disabled")

    @staticmethod
    def _friendly_error(error: str) -> str:
        """Заменить технические ошибки на понятные сообщения."""
        lower = error.lower()
        if "connection" in lower and "refused" in lower:
            return "Could not connect to Ollama.\nMake sure Ollama is running (ollama serve)."
        if ("404" in lower or "not found" in lower) and "model" in lower:
            return "Model not found in Ollama.\nRun: ollama pull llama3.2:1b"
        if "api" in lower and "key" in lower:
            return "OpenWeatherMap API key issue.\nCheck WEATHER_API_KEY in your .env file."
        return error
