PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Tedarikciler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad TEXT NOT NULL UNIQUE,
    iletisim TEXT,
    teslim_suresi_gun INTEGER NOT NULL DEFAULT 3 CHECK (teslim_suresi_gun >= 0),
    guvenilirlik_puani REAL NOT NULL DEFAULT 4.5 CHECK (guvenilirlik_puani BETWEEN 0.0 AND 5.0)
);

CREATE TABLE IF NOT EXISTS Urunler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad TEXT NOT NULL UNIQUE,
    kategori TEXT NOT NULL,
    birim_fiyat REAL NOT NULL CHECK (birim_fiyat >= 0),
    mevcut_stok INTEGER NOT NULL DEFAULT 0 CHECK (mevcut_stok >= 0),
    kritik_esik INTEGER NOT NULL DEFAULT 10 CHECK (kritik_esik >= 0),
    tedarikci_id INTEGER NOT NULL,
    FOREIGN KEY (tedarikci_id) REFERENCES Tedarikciler(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS StokHareketleri (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    urun_id INTEGER NOT NULL,
    hareket_tipi TEXT NOT NULL CHECK (hareket_tipi IN ('GIRIS', 'CIKIS')),
    miktar INTEGER NOT NULL CHECK (miktar > 0),
    tarih TEXT NOT NULL,
    aciklama TEXT,
    FOREIGN KEY (urun_id) REFERENCES Urunler(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS TedarikSiparisleri (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    urun_id INTEGER NOT NULL,
    tedarikci_id INTEGER NOT NULL,
    miktar INTEGER NOT NULL CHECK (miktar > 0),
    toplam_tutar REAL NOT NULL CHECK (toplam_tutar >= 0),
    durum TEXT NOT NULL DEFAULT 'BEKLIYOR' CHECK (durum IN ('BEKLIYOR', 'ONAYLANDI', 'IPTAL')),
    olusturma_tarihi TEXT NOT NULL,
    FOREIGN KEY (urun_id) REFERENCES Urunler(id) ON DELETE RESTRICT,
    FOREIGN KEY (tedarikci_id) REFERENCES Tedarikciler(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS AiOnerileri (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    urun_id INTEGER NOT NULL,
    strateji_tipi TEXT NOT NULL,
    onerilen_miktar INTEGER NOT NULL CHECK (onerilen_miktar >= 0),
    gerekce TEXT NOT NULL,
    kaynak TEXT NOT NULL DEFAULT 'GEMINI_API',
    olusturma_tarihi TEXT NOT NULL,
    FOREIGN KEY (urun_id) REFERENCES Urunler(id) ON DELETE CASCADE
);

-- Örnek Tedarikçiler
INSERT OR IGNORE INTO Tedarikciler (id, ad, iletisim, teslim_suresi_gun, guvenilirlik_puani) VALUES
(1, 'Anadolu Endüstriyel Tedarik', 'siparis@anadolutedarik.com.tr', 2, 4.8),
(2, 'Marmara Lojistik ve Malzeme', 'destek@marmaralojistik.com.tr', 4, 4.2),
(3, 'Kuzey Teknik Donanım', 'satis@kuzeyteknik.com.tr', 5, 3.9);

-- Örnek Ürünler (bazıları kritik eşiğin altında/eşit)
INSERT OR IGNORE INTO Urunler (id, ad, kategori, birim_fiyat, mevcut_stok, kritik_esik, tedarikci_id) VALUES
(1, 'Endüstriyel Sensör Modülü', 'Elektronik', 450.0, 6, 15, 1),
(2, 'Termal Etiket Rulosu (100lü)', 'Sarf Malzeme', 85.0, 12, 20, 2),
(3, '24V Güç Kaynağı', 'Elektronik', 620.0, 25, 10, 1),
(4, 'Karton Koli (60x40x40)', 'Ambalaj', 35.0, 18, 30, 2),
(5, 'Pnömatik Valf Seti', 'Mekanik', 1150.0, 4, 8, 3);

-- Örnek Geçmiş Stok Hareketleri
INSERT OR IGNORE INTO StokHareketleri (id, urun_id, hareket_tipi, miktar, tarih, aciklama) VALUES
(1, 1, 'GIRIS', 30, '2026-11-15', 'İlk stok girişi'),
(2, 1, 'CIKIS', 24, '2026-11-28', 'Üretim hattı çıkışı'),
(3, 2, 'GIRIS', 50, '2026-11-18', 'Depo alımı'),
(4, 2, 'CIKIS', 38, '2026-12-02', 'Paketleme çıkışı'),
(5, 3, 'GIRIS', 30, '2026-11-20', 'Stok girişi'),
(6, 3, 'CIKIS', 5, '2026-12-04', 'Bakım çıkışı'),
(7, 4, 'GIRIS', 60, '2026-11-22', 'Koli alımı'),
(8, 4, 'CIKIS', 42, '2026-12-05', 'Sevkiyat kullanımı'),
(9, 5, 'GIRIS', 12, '2026-11-25', 'Valf girişi'),
(10, 5, 'CIKIS', 8, '2026-12-07', 'Saha montaj çıkışı');