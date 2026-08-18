import json
from pathlib import Path
from datetime import datetime


class ChatMemory:
    def __init__(self, storage_dir=None, max_messages=20):
        base_dir = Path(storage_dir) if storage_dir else Path(__file__).resolve().parents[1]
        self.storage_dir = base_dir / "memory"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.history_path = self.storage_dir / "chat_history.json"
        self.max_messages = max_messages
        self._ensure_file()

    def _ensure_file(self):
        if not self.history_path.exists():
            self.history_path.write_text("[]", encoding="utf-8")

    def _read_history(self):
        try:
            raw = self.history_path.read_text(encoding="utf-8")
            if not raw.strip():
                return []
            data = json.loads(raw)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _write_history(self, entries):
        self.history_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")

    def append_turn(self, user_text, assistant_text):
        history = self._read_history()
        history.append({
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "user": str(user_text).strip(),
            "assistant": str(assistant_text).strip(),
        })
        if len(history) > self.max_messages:
            history = history[-self.max_messages:]
        self._write_history(history)

    def get_recent_messages(self, limit=8):
        history = self._read_history()
        return history[-limit:] if limit else history

    def build_context_prompt(self, limit=8):
        recent = self.get_recent_messages(limit)
        if not recent:
            return ""

        lines = []
        for item in recent:
            user = item.get("user", "").strip()
            assistant = item.get("assistant", "").strip()
            if user:
                lines.append(f"Kullanıcı: {user}")
            if assistant:
                lines.append(f"Yunus AI: {assistant}")

        if not lines:
            return ""

        return "Önceki konuşma bağlamı:\n" + "\n".join(lines)

    def clear(self):
        self._write_history([])
