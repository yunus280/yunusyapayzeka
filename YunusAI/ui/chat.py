import customtkinter as ctk


class ChatView(ctk.CTkFrame):
    def __init__(self, master, send_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.send_callback = send_callback

        self.messages = ctk.CTkTextbox(
            self,
            wrap="word",
            font=("Segoe UI", 15),
            corner_radius=16,
            border_width=1,
            fg_color="#101827",
            border_color="#1F2A3C",
            text_color="#E5E7EB",
            height=350,
        )

        self.messages.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(12, 8)
        )

        self.messages.configure(state="disabled")

        bottom = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        bottom.pack(
            fill="x",
            padx=12,
            pady=(0, 12)
        )

        self.entry = ctk.CTkEntry(
            bottom,
            height=46,
            placeholder_text="Yunus'a bir şey yaz...",
            corner_radius=14,
            border_width=1,
            fg_color="#0F172A",
            border_color="#334155",
            text_color="#F8FAFC",
            placeholder_text_color="#94A3B8",
            font=("Segoe UI", 14)
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        self.entry.bind("<Return>", self._enter)

        self.send_button = ctk.CTkButton(
            bottom,
            text="Gönder",
            width=110,
            height=46,
            corner_radius=14,
            fg_color="#14B8A6",
            hover_color="#0F9E94",
            font=("Segoe UI", 13, "bold"),
            command=self._send
        )

        self.send_button.pack(side="right")

    # ================================================================
    # ENTER
    # ================================================================

    def _enter(self, event):
        self._send()
        return "break"

    # ================================================================
    # GÖNDER
    # ================================================================

    def _send(self):
        text = self.entry.get().strip()

        if not text:
            return

        self.entry.delete(
            0,
            "end"
        )

        self.add_message(
            "Sen",
            text
        )

        self.send_callback(text)

    # ================================================================
    # MESAJ EKLE
    # ================================================================

    def add_message(self, sender, text):
        self.messages.configure(
            state="normal"
        )

        message = f"{sender}:\n{text}\n\n"

        self.messages.insert(
            "end",
            message
        )

        self.messages.see(
            "end"
        )

        self.messages.configure(
            state="disabled"
        )

    # ================================================================
    # GİRİŞİ AÇ / KAPAT
    # ================================================================

    def set_input_enabled(self, enabled):
        state = "normal" if enabled else "disabled"

        self.entry.configure(
            state=state
        )

        self.send_button.configure(
            state=state
        )