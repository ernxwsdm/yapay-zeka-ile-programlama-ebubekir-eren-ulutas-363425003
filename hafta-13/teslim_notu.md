# Teslim Notu

**Öğrenci:** Ebubekir Eren Ulutaş (`363425003`)

## Kurulum
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## API Anahtarı Ayarı
`.env.example` dosyasını `.env` olarak kopyalayıp kendi `OPENAI_API_KEY` değerinizi girin veya terminalde ortam değişkeni olarak tanımlayın:
```bash
export OPENAI_API_KEY="sk-..."   # Windows PowerShell: $env:OPENAI_API_KEY="sk-..."
```

## Çalıştırma
```bash
python main.py
```

## Teslim Öncesi Hatırlatma
- `ornek_kodlar/` üzerinde menüden `1` ve `2` seçeneklerini çalıştırarak `output/README.md`, `output/docs/*.md`, `output/kalite_raporu.txt` ve `logs/islem_gecmisi.csv` dosyalarını oluşturun.
- En az 2 ekran görüntüsü ekleyip `test_sonuclari.md` tablosunu gerçek çıktılarla güncelleyin.
- `.env` dosyasını ve `.venv` klasörünü teslim arşivine dahil etmeyin.
