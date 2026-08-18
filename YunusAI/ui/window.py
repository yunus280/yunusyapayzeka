import threading
import customtkinter as ctk
from tkinter import simpledialog

from config import APP_TITLE, WINDOW_SIZE
from ai.ollama import OllamaAI
from files.file_manager import SecureFileManager
from memory.memory import ChatMemory
from system.pc_control import LocalPCController
from ui.chat import ChatView
from ui.buttons import ButtonBar
from voice.microphone import MicrophoneManager
from voice.tts import speak, stop as stop_voice
from web.web_search import SafeWebSearcher


class YunusApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(900, 600)
        self.configure(fg_color="#0B1220")

        self.memory = ChatMemory()
        self.file_manager = SecureFileManager()
        self.web_searcher = SafeWebSearcher()
        self.pc_controller = LocalPCController()
        self.ai = OllamaAI(memory=self.memory, web_searcher=self.web_searcher, pc_controller=self.pc_controller)
        self.voice_enabled = True
        self.ai_busy = False
        self.microphone = MicrophoneManager()

        self.build_ui()

    # ============================================================
    # ARAYÜZ
    # ============================================================

    def build_ui(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(
            self,
            width=260,
            corner_radius=0,
            fg_color="#101827"
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        header = ctk.CTkFrame(sidebar, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(24, 8))

        ctk.CTkLabel(
            header,
            text="YUNUS AI",
            font=("Segoe UI", 26, "bold"),
            text_color="#F8FAFC"
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="yerel yapay zeka asistanı",
            font=("Segoe UI", 12),
            text_color="#94A3B8"
        ).pack(anchor="w", pady=(4, 0))

        self.status = ctk.CTkFrame(sidebar, corner_radius=12, fg_color="#0F172A")
        self.status.pack(fill="x", padx=18, pady=(12, 18))

        self.status_label = ctk.CTkLabel(
            self.status,
            text="● Hazır",
            font=("Segoe UI", 12, "bold"),
            text_color="#A7F3D0"
        )
        self.status_label.pack(pady=10)

        self.button_bar = ButtonBar(
            sidebar,
            self.new_chat,
            self.toggle_voice,
            self.stop_voice,
            self.clear_memory,
            self.open_file,
            self.search_web,
            self.pc_control_dialog,
            self.listen_voice_command,
        )
        self.button_bar.pack(fill="x", padx=16, pady=(0, 18))

        info = ctk.CTkFrame(sidebar, fg_color="#0F172A", corner_radius=14)
        info.pack(fill="x", side="bottom", padx=16, pady=18)

        ctk.CTkLabel(info, text="Model\nQwen3:8b", justify="left", font=("Segoe UI", 12, "bold"), text_color="#E2E8F0").pack(anchor="w", padx=14, pady=(14, 4))
        ctk.CTkLabel(info, text="Bağlantı\nOllama", justify="left", font=("Segoe UI", 12), text_color="#94A3B8").pack(anchor="w", padx=14, pady=(0, 14))

        main = ctk.CTkFrame(self, corner_radius=20, fg_color="#0F172A")
        main.grid(row=0, column=1, sticky="nsew", padx=12, pady=12)

        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(0, weight=1)

        self.chat = ChatView(main, self.send_message)
        self.chat.grid(row=0, column=0, sticky="nsew")

        self.chat.add_message("Yunus AI", "Merhaba! Ben Yunus AI. Hazırım.\nİstersen bir dosya açabilir, web'de bakabilir veya sohbet etmeye başlayabiliriz.")

    # ============================================================
    # DURUM
    # ============================================================

    def set_status(self, text):
        color = "#A7F3D0"
        if "hata" in text.lower() or "durdur" in text.lower():
            color = "#FCA5A5"
        elif "düşünüyor" in text.lower() or "arama" in text.lower():
            color = "#FDE68A"

        self.after(
            0,
            lambda: self.status_label.configure(text=text, text_color=color)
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

    def clear_memory(self):
        self.memory.clear()
        self.ai.clear_chat()
        self.chat.add_message("Yunus AI", "Hafıza temizlendi. Yeni bir konuşma başlatıldı.")
        self.set_status("● Hafıza temizlendi")

    def open_file(self):
        path = self.file_manager.open_file_dialog()
        if not path:
            return

        try:
            summary = self.file_manager.inspect_file(path)
            self.chat.add_message("Yunus AI", f"Dosya incelendi:\n{summary}")
            try:
                preview_data = self.file_manager.read_text_preview(path)
            except Exception:
                preview_data = None

            if preview_data and preview_data["is_large"]:
                self.chat.add_message(
                    "Yunus AI",
                    (
                        "Büyük dosya modu aktif.\n"
                        f"Toplam karakter: {preview_data['total_chars']}\n"
                        f"Gösterilen bölüm: 0 - {len(preview_data['preview'])}\n"
                        "İstersen bu dosyayı parça parça da okuyabiliriz."
                    )
                )
            self.set_status("● Dosya incelendi")
        except Exception as exc:
            self.chat.add_message("Yunus AI", f"Dosya açılamadı: {exc}")
            self.set_status("● Dosya hatası")

    def pc_control_dialog(self):
        try:
            command = simpledialog.askstring("PC Kontrol", "Ne yapmasını istersin? (örn: masaüstünü aç, belgeleri listele, sistem bilgisi)")
        except Exception:
            command = None

        if not command or not str(command).strip():
            return

        self.handle_pc_command(str(command).strip())

    def handle_pc_command(self, command):
        try:
            result = self.pc_controller.handle_command(command)
            self.chat.add_message("Yunus AI", result)
            self.set_status("● PC kontrol tamamlandı")
        except Exception as exc:
            self.chat.add_message("Yunus AI", f"PC kontrolü reddedildi: {exc}")
            self.set_status("● PC kontrol hatası")

    def listen_voice_command(self):
        if not self.microphone.available():
            self.chat.add_message("Yunus AI", "Mikrofon ve ses tanıma kütüphanesi kurulu değil. Lütfen Python 3.12 sanal ortamında SpeechRecognition ve PyAudio kurulumunu yap.")
            self.set_status("● Mikrofon yok")
            return

        self.set_status("● Mikrofon dinliyor...")

        def callback(text, error):
            if error:
                self.after(0, lambda: self.chat.add_message("Yunus AI", f"Sesli komut alınamadı: {error}"))
                self.after(0, lambda: self.set_status("● Ses tanıma hatası"))
                return
            if not text:
                self.after(0, lambda: self.chat.add_message("Yunus AI", "Konuşma anlaşılamadı."))
                self.after(0, lambda: self.set_status("● Anlaşılmadı"))
                return

            self.after(0, lambda: self.chat.add_message("Sen", text))

            if self.pc_controller.is_pc_request(text):
                self.after(0, lambda: self.handle_pc_command(text))
            else:
                self.after(0, lambda: self.send_message(text))

        self.microphone.listen(callback)

    def search_web(self):
        try:
            query = simpledialog.askstring("Web Arama", "Ne aratmamı istersin?")
        except Exception:
            query = None

        if not query or not str(query).strip():
            return

        search_text = str(query).strip()
        self.set_status("● Web arama yapılıyor...")

        try:
            result = self.web_searcher.search(search_text, max_results=3)
            self.chat.add_message("Yunus AI", result)
            self.set_status("● Web araması tamamlandı")
        except Exception as exc:
            self.chat.add_message("Yunus AI", f"Web araması yapılamadı: {exc}")
            self.set_status("● Web arama hatası")