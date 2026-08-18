# Yunus AI

Yunus AI, yerel Ollama modeli ile çalışan ve masaüstü arayüzü olan bir Türkçe yapay zeka asistanıdır.

## Özellikler
- Türkçe sohbet arayüzü
- Ollama entegrasyonu (`qwen3:8b`)
- Sesli cevap desteği (Windows TTS / pyttsx3)
- Yeni sohbet başlatma, sesi kapatma ve kullanıcı dostu arayüz
- Büyük dosya desteği: uzun metin dosyalarını önizleme ve parça parça okuma
- Flutter tabanlı mobil istemci iskeleti
- Telefonda kullanılmak üzere bilgisayara bağlanan mobil API

## Gereksinimler
- Python 3.12.x (PyAudio için bu sürüm gereklidir)
- Ollama kurulu ve çalışır durumda
- Windows ortamı için uygun ses altyapısı

## Kurulum
1. Proje klasörüne girin:
   ```powershell
   cd "C:\Users\Bilgisayarım\.copilot\repos\copilot-worktrees\yunusyapayzeka\yunus280-jubilant-adventure"
   ```
2. Sanal ortam oluşturun:
   ```powershell
   py -3.12 -m venv "YunusAI\.venv"
   ```
3. Sanal ortamı etkinleştirin:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   & "YunusAI\.venv\Scripts\Activate.ps1"
   ```
4. Bağımlılıkları kurun:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
5. Ollama'yı çalıştırın ve modeli indirin:
   ```powershell
   ollama pull qwen3:8b
   ```
6. Uygulamayı başlatın:
   ```powershell
   cd YunusAI
   python main.py
   ```

Alternatif olarak tek tıklamayla başlatma için `run_yunus.bat` dosyasını çalıştırın.

## Mobil kullanım
Telefon için `mobile_app/` klasöründe Flutter istemcisi eklendi.

Bilgisayarda mobil API başlatma:

```powershell
cd "C:\Users\Bilgisayarım\.copilot\repos\copilot-worktrees\yunusyapayzeka\yunus280-jubilant-adventure\YunusAI"
& ".\.venv\Scripts\Activate.ps1"
python -m uvicorn mobile_api:app --host 0.0.0.0 --port 8000
```

Telefon uygulamasında bilgisayarın yerel IP adresini `http://IP:8000` olarak girmen gerekir.

## Yapılandırma
`YunusAI/config.py` dosyası içinde temel ayarlar bulunur:
- `OLLAMA_URL`: Ollama API adresi
- `MODEL`: kullanılacak model
- `SYSTEM_PROMPT`: asistanın sistem mesajı

## Notlar
- Uygulama yerel ağ üzerinden Ollama API'ye bağlanır.
- Eğer Ollama çalışmıyorsa, uygulama bağlantı hatası döndürür.
- Sesli çıktı için Windows ses sürücüsü ve uygun TTS dili kurulu olmalıdır.
