import requests
from config import OLLAMA_URL, MODEL, SYSTEM_PROMPT
from system.pc_control import LocalPCController
from web.web_search import SafeWebSearcher


class OllamaAI:

    def __init__(self, memory=None, web_searcher=None, pc_controller=None):
        self.memory = memory
        self.web_searcher = web_searcher or SafeWebSearcher()
        self.pc_controller = pc_controller or LocalPCController()
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

    def _build_request_messages(self, text):
        request_messages = list(self.messages)
        request_messages.append({"role": "user", "content": text})

        if self.memory is not None:
            memory_context = self.memory.build_context_prompt(limit=6)
            if memory_context:
                request_messages.insert(
                    1,
                    {"role": "system", "content": memory_context}
                )

        web_context = self._build_web_context(text)
        if web_context:
            request_messages.insert(
                1,
                {"role": "system", "content": web_context}
            )

        return request_messages

    def _build_web_context(self, text):
        lowered = str(text).lower().strip()
        if not lowered:
            return ""

        prompts = [
            "web ara ", "web arama ", "internette ara ", "internetten ara ",
            "arama yap ", "araştır ", "internet ara ", "search web ",
            "web search ", "son dakika ", "güncel ", "haber ", "youtube ara ",
            "youtube arama ", "forum ara ", "forum arama ", "topluluk ara ",
            "forumları ara ", "forumu ara "
        ]

        query = text.strip()
        for prefix in prompts:
            if lowered.startswith(prefix):
                query = text[len(prefix):].strip()
                break
        else:
            if any(keyword in lowered for keyword in ["web", "internet", "arama", "search", "news", "haber", "güncel", "youtube", "forum", "forumlar", "topluluk"]):
                query = text
            else:
                return ""

        if len(query) < 2:
            return ""

        try:
            if "youtube" in lowered or "video" in lowered:
                return self.web_searcher.youtube_search(query, max_results=3)
            if "forum" in lowered or "topluluk" in lowered or "community" in lowered:
                return self.web_searcher.forum_search(query, max_results=3)
            return self.web_searcher.search_all(query, max_results=3)
        except Exception as exc:
            return f"Web arama hatası: {exc}"

    def ask(self, text):

        text = str(text).strip()

        if not text:
            return "Bir şey söylemedin."

        if self.pc_controller and self.pc_controller.is_pc_request(text):
            return self.pc_controller.handle_command(text)

        self.messages.append(
            {
                "role": "user",
                "content": text
            }
        )

        try:
            request_messages = self._build_request_messages(text)

            print("=" * 60)
            print("KULLANICI MESAJI:")
            print(text)
            print("=" * 60)
            print("AI'YA GÖNDERİLİYOR...")

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "messages": request_messages,
                    "think": False,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 512
                    }
                },
                timeout=180
            )

            print("OLLAMA STATUS:", response.status_code)
            response.raise_for_status()

            data = response.json()
            print("OLLAMA CEVABI ALINDI.")

            message = data.get("message", {})
            answer = message.get("content", "").strip()

            if not answer:
                print("OLLAMA BOŞ CEVAP DÖNDÜRDÜ.")
                return "Yunus boş cevap döndürdü."

            self.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

            if self.memory is not None:
                self.memory.append_turn(text, answer)

            print("CEVAP:")
            print(answer)
            print("=" * 60)

            return answer

        except requests.exceptions.ConnectionError:
            print("OLLAMA BAĞLANTI HATASI.")
            return "Ollama'ya bağlanamadım. Lütfen Ollama'nın çalıştığından emin ol."

        except requests.exceptions.Timeout:
            print("OLLAMA ZAMAN AŞIMI.")
            return "Yunus'un cevabı zaman aşımına uğradı. Model cevap vermekte çok uzun sürdü."

        except Exception as e:
            print("OLLAMA HATASI:", repr(e))
            return f"Yunus AI hatası: {e}"

    def clear_chat(self):
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        if self.memory is not None:
            self.memory.clear()