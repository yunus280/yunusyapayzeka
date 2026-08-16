# ============================================================
# YUNUS AI - MİKROFON
# ============================================================

import threading
import time

try:
    import speech_recognition as sr
except ImportError:
    sr = None


class MicrophoneManager:

    def __init__(self):
        self.listening = False
        self.stop_requested = False

        if sr:
            self.recognizer = sr.Recognizer()

            # Konuşmanın erken kesilmesini önlemek için
            self.recognizer.pause_threshold = 1.5
            self.recognizer.phrase_threshold = 0.2
            self.recognizer.non_speaking_duration = 0.8

            # Otomatik enerji ayarı
            self.recognizer.dynamic_energy_threshold = True

    def available(self):
        return sr is not None

    def stop(self):
        self.stop_requested = True
        self.listening = False

    def listen(self, callback):

        if not sr:
            callback(
                None,
                "SpeechRecognition kurulu değil."
            )
            return

        if self.listening:
            return

        self.listening = True
        self.stop_requested = False

        def worker():

            try:

                with sr.Microphone() as source:

                    # Mikrofonu ortama göre ayarla
                    self.recognizer.adjust_for_ambient_noise(
                        source,
                        duration=0.7
                    )

                    if self.stop_requested:
                        return

                    # Kullanıcı konuşmaya başlasın
                    audio = self.recognizer.listen(
                        source,
                        timeout=None,
                        phrase_time_limit=None
                    )

                if self.stop_requested:
                    return

                try:

                    text = self.recognizer.recognize_google(
                        audio,
                        language="tr-TR"
                    )

                    text = text.strip()

                    if text:
                        callback(text, None)
                    else:
                        callback(
                            None,
                            "Konuşma anlaşılmadı."
                        )

                except sr.UnknownValueError:

                    callback(
                        None,
                        "Söylediğini anlayamadım."
                    )

                except sr.RequestError as e:

                    callback(
                        None,
                        f"Ses tanıma bağlantı hatası: {e}"
                    )

            except Exception as e:

                callback(
                    None,
                    f"Mikrofon hatası: {e}"
                )

            finally:

                self.listening = False

        threading.Thread(
            target=worker,
            daemon=True
        ).start()