import threading
import customtkinter as ctk

from config import APP_TITLE, WINDOW_SIZE
from ai.ollama import OllamaAI
from ui.chat import ChatView
from ui.buttons import ButtonBar
from voice.tts import speak, stop as stop_voice


class YunusApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(850, 550)

        self.ai = OllamaAI()
        self.voice_enabled = True
        self.ai_busy = False

        self.build_ui()

    # ============================================================
    # ARAYÜZ
    # ============================================================

    def build_ui(self):

        self.grid_columnconfigure(
            1,
            weight=1
        )

        self.grid_rowconfigure(
            0,
            weight=1
        )

        # --------------------------------------------------------
        # SOL PANEL
        # --------------------------------------------------------

        sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0
        )

        sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="YUNUS AI",
            font=("Segoe UI", 25, "bold")
        ).pack(
            pady=(30, 5)
        )

        ctk.CTkLabel(
            sidebar,
            text="Yerel Yapay Zeka"
        ).pack(
            pady=(0, 25)
        )

        self.status = ctk.CTkLabel(
            sidebar,
            text="● Hazır"
        )

        self.status.pack(
            pady=10
        )

        # --------------------------------------------------------
        # BUTONLAR
        # --------------------------------------------------------

        self.button_bar = ButtonBar(
            sidebar,
            self.new_chat,
            self.toggle_voice,
            self.stop_voice
        )

        self.button_bar.pack(
            fill="x",
            padx=10,
            pady=15
        )

        ctk.CTkLabel(
            sidebar,
            text="Model\nQwen3:8b\n\nBağlantı\nOllama",
            justify="left"
        ).pack(
            side="bottom",
            anchor="w",
            padx=20,
            pady=25
        )

        # --------------------------------------------------------
        # ANA PANEL
        # --------------------------------------------------------

        main = ctk.CTkFrame(
            self,
            corner_radius=0
        )

        main.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        main.grid_rowconfigure(
            0,
            weight=1
        )

        main.grid_columnconfigure(
            0,
            weight=1
        )

        self.chat = ChatView(
            main,
            self.send_message
        )

        self.chat.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.chat.add_message(
            "Yunus AI",
            "Merhaba! Ben Yunus AI. Hazırım."
        )

    # ============================================================
    # DURUM
    # ============================================================

    def set_status(self, text):

        self.after(
            0,
            lambda: self.status.configure(text=text)
        )

    # ============================================================
    # MESAJ GÖNDER
    # ============================================================

    def send_message(self, text):

        if self.ai_busy:
            return

        text = str(text).strip()

        if not text:
            return

        print()
        print("=" * 60)
        print("KULLANICI MESAJI:")
        print(text)
        print("=" * 60)

        self.ai_busy = True

        self.chat.set_input_enabled(False)

        self.set_status(
            "● Yunus düşünüyor..."
        )

        thread = threading.Thread(
            target=self.ask_ai,
            args=(text,),
            daemon=True
        )

        thread.start()

    # ============================================================
    # AI
    # ============================================================

    def ask_ai(self, text):

        print("AI'YA GÖNDERİLİYOR...")

        try:

            answer = self.ai.ask(
                text
            )

            print("AI CEVABI:")
            print(answer)

            self.after(
                0,
                lambda a=answer:
                self.receive_answer(a)
            )

        except Exception as e:

            print()
            print("WINDOW AI HATASI:")
            print(repr(e))

            self.after(
                0,
                lambda e=e:
                self.receive_answer(
                    f"Bir hata oluştu: {e}"
                )
            )

    # ============================================================
    # AI CEVABI
    # ============================================================

    def receive_answer(self, answer):

        self.chat.add_message(
            "Yunus AI",
            answer
        )

        self.ai_busy = False

        self.chat.set_input_enabled(
            True
        )

        self.chat.entry.focus_set()

        self.set_status(
            "● Hazır"
        )

        # --------------------------------------------------------
        # SESLİ CEVAP
        # --------------------------------------------------------

        if self.voice_enabled and answer:

            try:

                speak(
                    answer
                )

            except Exception as e:

                print(
                    "SES HATASI:",
                    repr(e)
                )

    # ============================================================
    # SES AÇ / KAPAT
    # ============================================================

    def toggle_voice(self):

        self.voice_enabled = not self.voice_enabled

        if self.voice_enabled:

            self.button_bar.voice_button.configure(
                text="🔊 Ses Açık"
            )

            self.set_status(
                "● Sesli cevap açık"
            )

        else:

            stop_voice()

            self.button_bar.voice_button.configure(
                text="🔇 Ses Kapalı"
            )

            self.set_status(
                "● Sesli cevap kapalı"
            )

    # ============================================================
    # SESİ DURDUR
    # ============================================================

    def stop_voice(self):

        try:
            stop_voice()
        except Exception as e:
            print(
                "Ses durdurma hatası:",
                repr(e)
            )

        self.set_status(
            "● Ses durduruldu"
        )

    # ============================================================
    # YENİ SOHBET
    # ============================================================

    def new_chat(self):

        stop_voice()

        self.ai.clear_chat()

        self.chat.messages.configure(
            state="normal"
        )

        self.chat.messages.delete(
            "1.0",
            "end"
        )

        self.chat.messages.configure(
            state="disabled"
        )

        self.chat.add_message(
            "Yunus AI",
            "Yeni sohbet başladı. Hazırım."
        )

        self.ai_busy = False

        self.chat.set_input_enabled(
            True
        )

        self.set_status(
            "● Hazır"
        )