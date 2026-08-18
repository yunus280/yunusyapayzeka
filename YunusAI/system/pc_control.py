import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


class LocalPCController:
    """Güvenli yerel PC komutları için basit ve kontrollü ağaç."""

    def __init__(self, allowed_roots=None):
        self.home = Path.home()
        self.project_root = Path.cwd().resolve()
        default_roots = [self.home, self.project_root]
        if allowed_roots:
            default_roots.extend(Path(p).resolve() for p in allowed_roots)

        self.allowed_roots = []
        for root in default_roots:
            try:
                self.allowed_roots.append(root if root.exists() else root.parent)
            except Exception:
                pass

        self.allowed_roots = list(dict.fromkeys(self.allowed_roots))

        self.safe_apps = {
            "notepad": "notepad.exe",
            "hesap makinesi": "calc.exe",
            "calculator": "calc.exe",
            "cmd": "cmd.exe",
            "komut istemi": "cmd.exe",
            "paint": "mspaint.exe",
            "resim": "mspaint.exe",
            "explorer": "explorer.exe",
            "gezgin": "explorer.exe",
            "task manager": "taskmgr.exe",
            "görev yöneticisi": "taskmgr.exe",
        }

    def _normalize(self, text):
        text = str(text).lower().strip()
        replacements = {
            "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u",
            "é": "e", "à": "a", "â": "a", "î": "i", "û": "u", "ò": "o",
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text

    def is_pc_request(self, text):
        t = self._normalize(text)
        if not t:
            return False

        strong_target_words = [
            "masaustu", "masaüstü", "desktop", "dizin", "klasor", "klasör",
            "dosya", "uygulama", "bilgisayar", "pc", "sistem", "bilgi",
            "notepad", "hesap", "calc", "cmd", "paint", "explorer", "gezgin",
            "task manager", "gorev", "belge", "resim", "video", "klasorler",
            "dokuman", "indirilenler", "downloads"
        ]

        command_words = [
            "ac", "aç", "goster", "göster", "listele", "listesi", "bilgisi",
            "konum", "konumunu", "acabilir", "açabilir"
        ]

        dangerous = [
            "sil", "kaldir", "yazdir", "print", "shutdown", "kapat",
            "reboot", "yeniden baslat", "taskkill", "del ", "rm -rf",
            "format", "regedit", "cmd /c", "powershell", "net user",
            "iptables", "baslat", "start ", "calistir"
        ]
        dangerous = [self._normalize(d) for d in dangerous]
        if any(d in t for d in dangerous):
            return False

        has_target = any(word in t for word in strong_target_words)
        has_command = any(word in t for word in command_words)

        if has_target and has_command:
            return True

        if "sistem bilgisi" in t or "pc bilgisi" in t or "bilgisayar bilgisi" in t:
            return True

        if any(app in t for app in ["notepad", "cmd", "calculator", "paint", "explorer", "task manager", "komut istemi", "hesap makinesi"]):
            return True

        return False

    def _get_special_folder(self, name):
        key = self._normalize(name)
        folders = {
            "masaustu": self.home / "Desktop",
            "desktop": self.home / "Desktop",
            "belgeler": self.home / "Documents",
            "documents": self.home / "Documents",
            "indirilenler": self.home / "Downloads",
            "downloads": self.home / "Downloads",
            "resimler": self.home / "Pictures",
            "pictures": self.home / "Pictures",
            "videolar": self.home / "Videos",
            "videos": self.home / "Videos",
            "ana dizin": self.home,
            "home": self.home,
            "proje": self.project_root,
            "repo": self.project_root,
        }
        return folders.get(key)

    def _extract_path(self, text):
        t = str(text)
        raw_path = None

        match = re.search(r"([A-Za-z]:[\\/][^\n\r\"]+)", t)
        if match:
            raw_path = match.group(1)
        else:
            match = re.search(r'([A-Za-z]:\\\\[^\n\r\"]+)', t)
            if match:
                raw_path = match.group(1)

        if raw_path:
            candidate = Path(raw_path)
            if self._is_allowed_path(candidate):
                return candidate
            return None

        for keyword in ["masaustu", "masaüstü", "desktop", "belgeler", "documents", "indirilenler", "downloads", "resimler", "pictures", "ana dizin", "home", "proje", "repo"]:
            if keyword in self._normalize(t):
                folder = self._get_special_folder(keyword)
                if folder:
                    return folder

        return None

    def _is_allowed_path(self, candidate):
        try:
            resolved = Path(candidate).expanduser().resolve(strict=False)
        except Exception:
            return False

        for root in self.allowed_roots:
            try:
                resolved.relative_to(root.resolve())
                return True
            except ValueError:
                continue
        return False

    def _list_dir(self, target_path):
        folder = Path(target_path).expanduser()
        if not self._is_allowed_path(folder):
            raise ValueError("Bu klasör güvenli alan dışında olduğu için açılmadı.")
        if not folder.exists() or not folder.is_dir():
            raise ValueError("Klasör bulunamadı.")

        items = []
        for child in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
            kind = "klasör" if child.is_dir() else "dosya"
            size = ""
            if child.is_file():
                try:
                    size = f" ({child.stat().st_size} bayt)"
                except OSError:
                    size = ""
            items.append(f"- {child.name} [{kind}{size}]")
        return "\n".join(items) if items else "Klasör boş."

    def open_path(self, target):
        if isinstance(target, str):
            target = Path(target).expanduser()

        if not self._is_allowed_path(target):
            raise ValueError("Bu konum güvenli alan dışında; açılmasına izin verilmiyor.")

        try:
            if target.exists() and target.is_dir():
                if sys.platform.startswith("win"):
                    os.startfile(str(target))
                    return f"Klasör açıldı: {target}"
                subprocess.Popen(["open", str(target)] if sys.platform == "darwin" else ["xdg-open", str(target)])
                return f"Klasör açıldı: {target}"

            if target.exists() and target.is_file():
                if sys.platform.startswith("win"):
                    os.startfile(str(target))
                    return f"Dosya açıldı: {target}"
                subprocess.Popen(["open", str(target)] if sys.platform == "darwin" else ["xdg-open", str(target)])
                return f"Dosya açıldı: {target}"

            raise FileNotFoundError(f"Konum bulunamadı: {target}")
        except Exception as exc:
            raise RuntimeError(f"Açma işlemi başarısız oldu: {exc}") from exc

    def open_app(self, app_name):
        key = self._normalize(app_name)
        target = self.safe_apps.get(key)
        if not target:
            raise ValueError("Bu uygulama güvenli listeye dahil değil.")
        try:
            if sys.platform.startswith("win"):
                subprocess.Popen([target], shell=True)
                return f"Uygulama açıldı: {app_name}"
            raise RuntimeError("Sadece Windows sunucusu için güvenli uygulama açma desteği vardır.")
        except Exception as exc:
            raise RuntimeError(f"Uygulama açılamadı: {exc}") from exc

    def system_info(self):
        info = platform.uname()
        try:
            user_name = os.getlogin()
        except Exception:
            user_name = "bilinmiyor"
        return (
            "Sistem bilgisi:\n"
            f"- İşletim sistemi: {platform.system()} {platform.release()}\n"
            f"- Mimari: {platform.machine()}\n"
            f"- Çekirdek: {platform.version()}\n"
            f"- Makine: {info.node}\n"
            f"- Kullanıcı: {user_name}"
        )

    def handle_command(self, text):
        t = self._normalize(text)
        if not t:
            return "Boş komut algılanmadı."

        if any(word in t for word in ["sistem bilgisi", "pc bilgisi", "bilgisayar bilgisi", "isletim sistemi", "windows", "makine bilgisi"]):
            return self.system_info()

        app = None
        for name, value in self.safe_apps.items():
            if name in t:
                app = name
                break
        if app:
            return self.open_app(app)

        protected_path = self._extract_path(text)
        if protected_path is not None:
            if any(word in t for word in ["listele", "listesi", "goster", "göster", "içerik", "icerik", "klasor", "klasör", "dizin"]):
                return self._list_dir(protected_path)
            return self.open_path(protected_path)

        special = self._get_special_folder(text)
        if special is not None:
            if any(word in t for word in ["listele", "listesi", "goster", "göster", "içerik", "icerik", "klasor", "klasör", "dizin"]):
                return self._list_dir(special)
            return self.open_path(special)

        if any(word in t for word in ["masaustu", "masaüstü", "desktop", "klasor", "klasör", "dizin"]):
            folder = self._get_special_folder("masaustu")
            if folder is not None:
                if any(word in t for word in ["listele", "listesi", "goster", "göster", "içerik", "icerik"]):
                    return self._list_dir(folder)
                return self.open_path(folder)

        if any(word in t for word in ["listele", "listesi", "goster", "göster", "klasor", "klasör", "dizin"]):
            folder = self.project_root if self.project_root.exists() else self.home
            return self._list_dir(folder)

        return (
            "Güvenli yerel PC komutları şunlar: masaüstünü aç, belgeleri listele, "
            "resim klasörünü aç, sistem bilgisini göster. Tehlikeli silme, format veya sistem kapatma komutları engellenir."
        )
