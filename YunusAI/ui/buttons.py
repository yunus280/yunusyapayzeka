import customtkinter as ctk

class ButtonBar(ctk.CTkFrame):
    def __init__(self, master, new_chat_callback, voice_callback, stop_voice_callback, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkButton(self, text="＋ Yeni Sohbet", command=new_chat_callback).pack(fill="x", padx=8, pady=5)
        self.voice_button = ctk.CTkButton(self, text="🔊 Ses Açık", command=voice_callback)
        self.voice_button.pack(fill="x", padx=8, pady=5)
        ctk.CTkButton(self, text="⏹ Sesi Durdur", command=stop_voice_callback).pack(fill="x", padx=8, pady=5)
