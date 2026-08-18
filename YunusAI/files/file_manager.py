import json
from pathlib import Path


SAFE_FILE_EXTENSIONS = {
    ".txt", ".md", ".json", ".csv", ".yaml", ".yml", ".log"
}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
LARGE_FILE_THRESHOLD = 200_000
DEFAULT_PREVIEW_CHARS = 4000
DEFAULT_CHUNK_CHARS = 12000


class SecureFileManager:
    def __init__(self, allowed_root=None):
        base = Path(__file__).resolve().parents[2]
        self.allowed_root = Path(allowed_root).resolve() if allowed_root else base
        self.allowed_root.mkdir(parents=True, exist_ok=True)

    def _resolve_safe_path(self, file_path):
        candidate = Path(file_path).expanduser()
        try:
            resolved = candidate.resolve(strict=False)
        except OSError:
            return None

        try:
            resolved.relative_to(self.allowed_root.resolve())
        except ValueError:
            return None

        return resolved

    def _is_text_file(self, file_path):
        return file_path.suffix.lower() in SAFE_FILE_EXTENSIONS

    def _is_image_or_video(self, file_path):
        suffix = file_path.suffix.lower()
        return suffix in IMAGE_EXTENSIONS or suffix in VIDEO_EXTENSIONS

    def read_text_file(self, file_path):
        resolved = self._resolve_safe_path(file_path)
        if resolved is None or not resolved.exists() or not self._is_text_file(resolved):
            raise ValueError("Yalnızca belirlenen metin dosyaları okunur.")

        try:
            content = resolved.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = resolved.read_text(encoding="utf-8", errors="replace")

        return {
            "path": str(resolved),
            "type": "text",
            "content": content,
            "size_bytes": resolved.stat().st_size,
        }

    def read_text_preview(self, file_path, preview_chars=DEFAULT_PREVIEW_CHARS):
        data = self.read_text_file(file_path)
        content = data["content"]
        preview = content[:preview_chars]
        remaining = max(len(content) - len(preview), 0)
        return {
            "path": data["path"],
            "type": "text",
            "preview": preview,
            "size_bytes": data["size_bytes"],
            "is_large": data["size_bytes"] >= LARGE_FILE_THRESHOLD,
            "remaining_chars": remaining,
            "total_chars": len(content),
        }

    def read_text_chunk(self, file_path, start=0, chunk_chars=DEFAULT_CHUNK_CHARS):
        if start < 0:
            start = 0

        data = self.read_text_file(file_path)
        content = data["content"]
        end = min(start + chunk_chars, len(content))
        chunk = content[start:end]
        return {
            "path": data["path"],
            "type": "text",
            "chunk": chunk,
            "size_bytes": data["size_bytes"],
            "start": start,
            "end": end,
            "has_more": end < len(content),
            "total_chars": len(content),
        }

    def inspect_file(self, file_path):
        resolved = self._resolve_safe_path(file_path)
        if resolved is None or not resolved.exists():
            raise ValueError("Dosya bulunamadı veya güvenli alan dışındadır.")

        suffix = resolved.suffix.lower()

        if suffix in SAFE_FILE_EXTENSIONS:
            data = self.read_text_preview(resolved, preview_chars=DEFAULT_PREVIEW_CHARS)
            preview = data["preview"]
            large_note = ""
            if data["is_large"]:
                large_note = (
                    f"\n\nNot: Bu büyük bir dosya. "
                    f"Toplam {data['total_chars']} karakter içeriyor. "
                    f"Şu an ilk {len(preview)} karakter gösteriliyor."
                )
            return (
                f"Dosya: {resolved.name}\n"
                f"Tür: metin\n"
                f"Boyut: {data['size_bytes']} bayt\n\n"
                f"İçerik önizleme:\n{preview}"
                f"{large_note}"
            )

        if suffix in IMAGE_EXTENSIONS:
            return (
                f"Dosya: {resolved.name}\n"
                f"Tür: resim\n"
                f"Ek açıklama: Görsel önizleme için özel görüntü analizi eklenebilir.\n"
                f"Yol: {resolved}"
            )

        if suffix in VIDEO_EXTENSIONS:
            return (
                f"Dosya: {resolved.name}\n"
                f"Tür: video\n"
                f"Ek açıklama: Video analizi için ayrı medya işleme katmanı gerekir.\n"
                f"Yol: {resolved}"
            )

        return (
            f"Dosya: {resolved.name}\n"
            f"Tür: desteklenmeyen dosya\n"
            f"Sadece .txt, .md, .json, .csv, .yaml, .yml, .log türleri güvenli şekilde okunur."
        )

    def read_json_file(self, file_path):
        data = self.read_text_file(file_path)
        try:
            return json.loads(data["content"])
        except json.JSONDecodeError:
            raise ValueError("JSON formatı geçersiz.")

    def open_file_dialog(self):
        try:
            from tkinter import filedialog
            path = filedialog.askopenfilename(
                initialdir=str(self.allowed_root),
                title="Dosya seç",
                filetypes=[
                    ("Metin ve veri dosyaları", "*.txt *.md *.json *.csv *.yaml *.yml *.log"),
                    ("Resim dosyaları", "*.png *.jpg *.jpeg *.webp *.bmp *.gif"),
                    ("Video dosyaları", "*.mp4 *.avi *.mov *.mkv *.webm"),
                    ("Tüm dosyalar", "*.*"),
                ],
            )
            return path or None
        except Exception:
            return None
