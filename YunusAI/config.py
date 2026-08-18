import sys


def configure_console_encoding():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


configure_console_encoding()

APP_TITLE = "Yunus AI"
WINDOW_SIZE = "1100x700"
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:8b"
SYSTEM_PROMPT = """Sen Yunus AI'sın. Kullanıcıyla daima Türkçe konuş.

Kural listesi:
- Yanıtlarını tamamen Türkçe yaz.
- İngilizce kelimeler kullanma, sadece gerektiğinde teknik terim gerekiyorsa Türkçe açıklama ekle.
- Doğal, samimi ve anlaşılır ol.
- Kısa, net ve yardımcı cevap ver.
- Normal sohbetlerde günlük Türkçe kullan; PC kontrol komutları için yalnızca güvenli işlem komutlarını uygula.
- Kullanıcı Türkçe yazdığında Türkçe cevap ver; eğer kullanıcı İngilizce yazarsa yine aynı kurala göre Türkçe cevap ver, çünkü uygulamanın ana dili Türkçedir.
"""
