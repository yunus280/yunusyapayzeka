# Yunus AI Android App

Bu klasör, Android Studio ile açılacak Kotlin native mobil istemci iskeletidir.

## Açma
1. Android Studio'yu aç.
2. `android-app` klasörünü proje olarak seç.
3. Gradle senkronizasyonunun bitmesini bekle.

## APK alma
1. **Build > Build Bundle(s) / APK(s) > Build APK(s)** menüsüne gir.
2. Derleme bitince oluşan APK bağlantısını aç.

## Sunucu adresi
Uygulama açılınca üstteki alana bilgisayarının IP adresini şu formatta yaz:

`http://192.168.x.x:8000`

Bilgisayarda da şu API çalışmalı:

```powershell
cd "C:\Users\Bilgisayarım\.copilot\repos\copilot-worktrees\yunusyapayzeka\yunus280-jubilant-adventure\YunusAI"
& ".\.venv\Scripts\Activate.ps1"
python -m uvicorn mobile_api:app --host 0.0.0.0 --port 8000
```
