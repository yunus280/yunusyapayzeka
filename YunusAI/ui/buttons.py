import customtkinter as ctk


class ButtonBar(ctk.CTkFrame):
    def __init__(self, master, new_chat_callback, voice_callback, stop_voice_callback, clear_memory_callback=None, open_file_callback=None, search_web_callback=None, pc_control_callback=None, voice_command_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        btn_style = {
            "height": 40,
            "corner_radius": 12,
            "font": ("Segoe UI", 13, "bold"),
        }

        ctk.CTkButton(self, text="＋ Yeni Sohbet", command=new_chat_callback, fg_color="#1EA7A1", hover_color="#1C8D8A", **btn_style).pack(fill="x", padx=8, pady=5)

        self.voice_button = ctk.CTkButton(self, text="🔊 Ses Açık", command=voice_callback, fg_color="#2F4B7C", hover_color="#263C67", **btn_style)
        self.voice_button.pack(fill="x", padx=8, pady=5)

        ctk.CTkButton(self, text="⏹ Sesi Durdur", command=stop_voice_callback, fg_color="#374151", hover_color="#2E3747", **btn_style).pack(fill="x", padx=8, pady=5)

        if clear_memory_callback is not None:
            ctk.CTkButton(self, text="🧠 Hafızayı Temizle", command=clear_memory_callback, fg_color="#111827", hover_color="#1F2937", **btn_style).pack(fill="x", padx=8, pady=5)

        if open_file_callback is not None:
            ctk.CTkButton(self, text="📁 Dosya Aç", command=open_file_callback, fg_color="#0F766E", hover_color="#115E59", **btn_style).pack(fill="x", padx=8, pady=5)

        if search_web_callback is not None:
            ctk.CTkButton(self, text="🌐 Web Ara", command=search_web_callback, fg_color="#4338CA", hover_color="#3730A3", **btn_style).pack(fill="x", padx=8, pady=5)

        if pc_control_callback is not None:
            ctk.CTkButton(self, text="🖥️ PC Kontrol", command=pc_control_callback, fg_color="#7C3AED", hover_color="#6D28D9", **btn_style).pack(fill="x", padx=8, pady=5)

        if voice_command_callback is not None:
            ctk.CTkButton(self, text="🎙️ Sesli Komut", command=voice_command_callback, fg_color="#EA580C", hover_color="#C2410C", **btn_style).pack(fill="x", padx=8, pady=5)
