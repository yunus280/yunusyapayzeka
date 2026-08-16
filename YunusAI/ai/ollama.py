import requests
from config import OLLAMA_URL, MODEL, SYSTEM_PROMPT


class OllamaAI:

    def __init__(self):
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

    def ask(self, text):

        text = str(text).strip()

        if not text:
            return "Bir şey söylemedin."

        self.messages.append(
            {
                "role": "user",
                "content": text
            }
        )

        try:

            print("=" * 60)
            print("KULLANICI MESAJI:")
            print(text)
            print("=" * 60)
            print("AI'YA GÖNDERİLİYOR...")

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "messages": self.messages,

                    # Qwen3'ün uzun düşünme modunu kapatıyoruz.
                    # Basit sorular çok daha hızlı cevaplanacak.
                    "think": False,

                    "stream": False,

                    "options": {
                        "temperature": 0.7,

                        # Gereksiz derecede uzun cevapları engeller.
                        "num_predict": 512
                    }
                },

                # Ollama'nın ilk cevabı yüklemesi için yeterli süre.
                timeout=180
            )

            print("OLLAMA STATUS:", response.status_code)

            response.raise_for_status()

            data = response.json()

            print("OLLAMA CEVABI ALINDI.")

            message = data.get("message", {})

            answer = message.get(
                "content",
                ""
            ).strip()

            if not answer:

                print("OLLAMA BOŞ CEVAP DÖNDÜRDÜ.")

                return "Yunus boş cevap döndürdü."

            self.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

            print("CEVAP:")
            print(answer)
            print("=" * 60)

            return answer

        except requests.exceptions.ConnectionError:

            print("OLLAMA BAĞLANTI HATASI.")

            return (
                "Ollama'ya bağlanamadım. "
                "Lütfen Ollama'nın çalıştığından emin ol."
            )

        except requests.exceptions.Timeout:

            print("OLLAMA ZAMAN AŞIMI.")

            return (
                "Yunus'un cevabı zaman aşımına uğradı. "
                "Model cevap vermekte çok uzun sürdü."
            )

        except Exception as e:

            print("OLLAMA HATASI:", repr(e))

            return f"Yunus AI hatası: {e}"

    def clear_chat(self):

        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]