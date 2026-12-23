# Test Sonuçları Raporu

| Test | Girdi / Koşul | Beklenen Davranış | Gerçek Sonuç | Durum |
|------|---------------|-------------------|--------------|-------|
| T1 | Geçerli Java dosyası (`BankaHesabi.java`) | README oluşur; metotlar doğru adlandırılır. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T2 | Python + C++ + Java klasörü (`ornek_kodlar/`) | Üç analiz, birleşik README ve üç ek belge. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T3 | TXT veya boş kaynak dosyası | Atlanır; neden bildirilir. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T4 | Olmayan dosya yolu | Anlaşılır hata; menüye dönüş. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T5 | Eksik başlıklı README | Puan düşer; eksik başlıklar bildirilir. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T6 | API hatası / ağ yok | Hata kaydı; mevcut belge korunur. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T7 | Aynı isimli iki kaynak dosya | Çakışmasız belge yolları oluşturulur. | *(Çalıştırıp doldurunuz)* | Bekliyor |
| T8 | En az üç kod öğesini elle karşılaştırma | Ad, parametre ve davranış kodla tutarlıdır. | *(Çalıştırıp doldurunuz)* | Bekliyor |

## Elle Doğrulama (T8) Notları
1. **BankaHesabi.paraCek(double miktar)**: Bakiye yetersizse `false`, yeterliyse bakiyeden düşüp `true` döndürür.
2. **hesaplama.ortalama_hesapla(sayilar)**: Boş listede `ValueError` fırlatır, dolu listede `sum/len` döndürür.
3. **Dikdortgen.alan()**: `genislik * yukseklik` değerini `double` olarak döndürür.
