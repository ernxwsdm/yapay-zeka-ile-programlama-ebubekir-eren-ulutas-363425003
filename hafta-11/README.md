# Yapay Zekâ Destekli Kurumsal RAG Bilgi Sistemi

Bu proje, kurum içi insan kaynakları ve bilgi güvenliği yönetmeliği üzerinde çalışan, **Retrieval-Augmented Generation (RAG)** mimarisine dayalı bir soru-cevap sistemidir.

## Kullanılan Teknolojiler ve Sürümler
- **Programlama Dili:** Python 3.10+
- **Yapay Zekâ SDK:** `google-genai` (`>=1.0.0`)
- **Kullanılan Model:** `gemini-2.5-flash` (`temperature=0.0` ile halüsinasyon korumalı)

## Proje Dosya Yapısı
- `rag_sistemi.py`: Ana RAG uygulaması (`belgeyi_parcala`, `kelimelere_ayir`, `benzerlik_hesapla`, `ilgili_parcalari_getir`, `geminiye_sor`, `sorguyu_kaydet`, `rag_sistemi_calistir`).
- `kurum_belgesi.txt`: 15 maddelik kurumsal yönetmelik veri kaynağı.
- `test_calistirici.py`: Ödevdeki 5 belge içi ve 3 belge dışı soruyu otomatik çalıştırıp `rag_log.txt` ile `TEST_RAPORU.md` dosyalarını üreten test betiği.
- `requirements.txt`: Gerekli Python kütüphanesi.

## Kurulum ve Çalıştırma

1. **Kütüphaneyi yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Gemini API Anahtarını Tanımlayın (Güvenlik gereği kod içinde yer almaz):**
   - **Windows (PowerShell):**
     ```powershell
     $env:GEMINI_API_KEY="BURAYA_API_ANAHTARINIZI_YAZIN"
     ```
   - **Windows (CMD):**
     ```cmd
     set GEMINI_API_KEY=BURAYA_API_ANAHTARINIZI_YAZIN
     ```
   - **macOS / Linux:**
     ```bash
     export GEMINI_API_KEY="BURAYA_API_ANAHTARINIZI_YAZIN"
     ```
   *(Not: Ortam değişkeni ayarlanmazsa program açılışta anahtarı terminalden soracaktır.)*

3. **Etkileşimli Sistemi Başlatın:**
   ```bash
   python rag_sistemi.py
   ```
   Çıkmak için `q` yazıp Enter'a basın.

4. **8 Zorunlu Test Sorusunu Otomatik Çalıştırma (Teslim Dosyalarını Üretmek İçin):**
   ```bash
   python test_calistirici.py
   ```
   Bu komut çalıştırıldığında tüm test sorularını API üzerinden sorgular, `rag_log.txt` dosyasını ve teslimata ekleyebileceğiniz `TEST_RAPORU.md` dosyasını otomatik oluşturur.

## Eklenen İleri Seviye Özellikler (Ek Puan Kriterleri)
- API anahtarının ortam değişkeninden (`GEMINI_API_KEY`) güvenli okunması.
- Cevabın yanında kullanılan kaynak/parça numarasının (`[Kaynak #X]`) gösterilmesi.
- Türkçe sondan eklemeli kelimeler için kök yaklaşımı destekli benzerlik puanlaması ve eşik değer filtrelemesi.
